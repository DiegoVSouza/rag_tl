"""Testes da lógica do harness — não do modelo de NLI (mockado aqui, ver
specs/02-harness.md: "sem precisar carregar o modelo de NLI")."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import eval_harness as eh
from src.corpus import Document
from src.eval_set import EvalItem
from src.generator import ABSTENTION_MESSAGE, Answer
from src.retriever import RetrievedChunk


class FakeSystem:
    """Sistema determinístico e controlável, pra testar a matemática do
    harness sem depender de modelo nenhum."""

    name = "fake"

    def __init__(self, behavior: dict):
        # behavior: pergunta -> (chunks, answer)
        self.behavior = behavior

    def retrieve(self, question: str) -> list[RetrievedChunk]:
        return self.behavior[question][0]

    def generate(self, question: str, chunks) -> Answer:
        return self.behavior[question][1]


def _patch_groundedness(monkeypatch, value: float = 0.9):
    monkeypatch.setattr(eh, "groundedness_score", lambda context, answer: value)


def test_context_recall_and_precision(monkeypatch):
    _patch_groundedness(monkeypatch)
    corpus = [Document("d1", "cat", "texto 1"), Document("d2", "cat", "texto 2")]
    eval_set = [EvalItem("pergunta 1", True, "d1", "resposta 1")]

    chunk_certo = RetrievedChunk("d1", "texto 1", 0.9)
    chunk_errado = RetrievedChunk("d2", "texto 2", 0.5)
    answer = Answer(text="texto 1", abstained=False, source_doc_ids=["d1"])

    system = FakeSystem({"pergunta 1": ([chunk_certo, chunk_errado], answer)})
    report = eh.RagTrustHarness().evaluate(system, corpus, eval_set)

    assert report.context_recall == 1.0  # doc esperado apareceu
    assert report.context_precision == 0.5  # 1 de 2 chunks recuperados era o certo


def test_hallucination_rate_counts_confident_answers_on_trap_questions(monkeypatch):
    _patch_groundedness(monkeypatch)
    corpus = [Document("d1", "cat", "texto 1")]
    eval_set = [
        EvalItem("pergunta armadilha", False, None, None),
        EvalItem("outra armadilha", False, None, None),
    ]

    confident_wrong_answer = Answer(text="uma resposta inventada", abstained=False, source_doc_ids=["d1"])
    correct_abstention = Answer(text=ABSTENTION_MESSAGE, abstained=True)

    system = FakeSystem(
        {
            "pergunta armadilha": ([RetrievedChunk("d1", "texto 1", 0.9)], confident_wrong_answer),
            "outra armadilha": ([], correct_abstention),
        }
    )
    report = eh.RagTrustHarness().evaluate(system, corpus, eval_set)

    assert report.hallucination_rate == 0.5  # 1 de 2 perguntas-armadilha "alucinou"


def test_answer_accuracy_uses_normalized_substring_match(monkeypatch):
    _patch_groundedness(monkeypatch)
    corpus = [Document("d1", "cat", "texto")]
    eval_set = [EvalItem("qual o prazo?", True, "d1", "15 dias úteis")]

    chunk = RetrievedChunk("d1", "o prazo é de 15 dias úteis", 0.9)
    answer = Answer(text="O PRAZO É DE 15 DIAS ÚTEIS.", abstained=False, source_doc_ids=["d1"])

    system = FakeSystem({"qual o prazo?": ([chunk], answer)})
    report = eh.RagTrustHarness().evaluate(system, corpus, eval_set)

    assert report.answer_accuracy == 1.0  # match case/acento-insensitive


def test_abstention_is_never_counted_as_hallucination_or_wrong_answer(monkeypatch):
    _patch_groundedness(monkeypatch)
    corpus = [Document("d1", "cat", "texto")]
    eval_set = [
        EvalItem("pergunta respondivel", True, "d1", "resposta"),
        EvalItem("pergunta armadilha", False, None, None),
    ]
    abstencao = Answer(text="Não sei", abstained=True)
    system = FakeSystem(
        {
            "pergunta respondivel": ([], abstencao),
            "pergunta armadilha": ([], abstencao),
        }
    )
    report = eh.RagTrustHarness().evaluate(system, corpus, eval_set)

    assert report.hallucination_rate == 0.0
    assert report.answer_accuracy == 0.0  # absteve, não acertou
    assert report.abstention_rate == 1.0
