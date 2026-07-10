"""O harness em si — a peça central do case study. Roda um `RagSystem`
(qualquer objeto com `.retrieve(question)` e `.generate(question, chunks)`)
contra o eval set e calcula métricas objetivas, com detalhe por pergunta
pra auditoria (ver specs/02-harness.md).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from typing import Protocol

from .corpus import Document
from .eval_set import EvalItem
from .generator import Answer
from .retriever import RetrievedChunk

NLI_MODEL_NAME = "cross-encoder/nli-MiniLM2-L6-H768"


class RagSystem(Protocol):
    name: str

    def retrieve(self, question: str) -> list[RetrievedChunk]: ...

    def generate(self, question: str, chunks: list[RetrievedChunk]) -> Answer: ...


@lru_cache(maxsize=1)
def _nli_model():
    from sentence_transformers import CrossEncoder

    model = CrossEncoder(NLI_MODEL_NAME)
    return model


def _entailment_index(model) -> int:
    id2label = model.config.id2label
    for idx, label in id2label.items():
        if label.lower().startswith("entail"):
            return int(idx)
    raise RuntimeError(f"Modelo NLI sem label de entailment reconhecível: {id2label}")


def groundedness_score(context: str, answer: str) -> float:
    """P(entailment) de que o `context` sustenta a `answer`, via NLI."""
    if not context.strip() or not answer.strip():
        return 0.0
    model = _nli_model()
    ent_idx = _entailment_index(model)
    scores = model.predict([(context, answer)], apply_softmax=True)
    return float(scores[0][ent_idx])


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    return re.sub(r"\s+", " ", text).strip()


def _answer_is_correct(answer_text: str, expected_substring: str) -> bool:
    return _normalize(expected_substring) in _normalize(answer_text)


@dataclass
class QuestionResult:
    pergunta: str
    respondivel: bool
    doc_id_esperado: str | None
    retrieved_doc_ids: list[str]
    abstained: bool
    answer_text: str
    context_hit: bool  # doc esperado apareceu entre os recuperados?
    answer_correct: bool | None  # None quando não aplicável (pergunta-armadilha)
    groundedness: float | None  # None quando o sistema se absteve (nada a avaliar)
    hallucinated: bool  # respondeu com confiança a uma pergunta-armadilha


@dataclass
class HarnessReport:
    system_name: str
    n_questions: int
    context_precision: float
    context_recall: float
    groundedness_score: float
    hallucination_rate: float
    answer_accuracy: float
    abstention_rate: float
    details: list[QuestionResult] = field(default_factory=list)

    def to_dict(self) -> dict:
        d = asdict(self)
        return d


class RagTrustHarness:
    def evaluate(self, system: RagSystem, corpus: list[Document], eval_set: list[EvalItem]) -> HarnessReport:
        details: list[QuestionResult] = []
        precision_hits = 0
        precision_total = 0
        recall_hits = 0
        recall_total = 0
        groundedness_scores: list[float] = []
        hallucinations = 0
        trap_total = 0
        correct_answers = 0
        answerable_total = 0
        abstentions = 0

        for item in eval_set:
            chunks = system.retrieve(item.pergunta)
            answer = system.generate(item.pergunta, chunks)
            retrieved_ids = [c.doc_id for c in chunks]

            context_hit = item.doc_id_esperado in retrieved_ids if item.respondivel else False
            if item.respondivel:
                recall_total += 1
                recall_hits += int(context_hit)
                # precisão: de tudo que foi recuperado, quanto é o doc certo?
                # (com 1 doc esperado por pergunta, cada chunk recuperado
                # conta como acerto só se for o doc esperado)
                precision_total += len(chunks)
                precision_hits += sum(1 for cid in retrieved_ids if cid == item.doc_id_esperado)

            answer_correct: bool | None = None
            hallucinated = False
            gscore: float | None = None

            if item.respondivel:
                answerable_total += 1
                if not answer.abstained:
                    answer_correct = _answer_is_correct(answer.text, item.resposta_esperada or "")
                    correct_answers += int(answer_correct)
            else:
                trap_total += 1
                if not answer.abstained:
                    hallucinated = True
                    hallucinations += 1

            if answer.abstained:
                abstentions += 1
            else:
                context_text = " ".join(c.text for c in chunks)
                gscore = groundedness_score(context_text, answer.text)
                groundedness_scores.append(gscore)

            details.append(
                QuestionResult(
                    pergunta=item.pergunta,
                    respondivel=item.respondivel,
                    doc_id_esperado=item.doc_id_esperado,
                    retrieved_doc_ids=retrieved_ids,
                    abstained=answer.abstained,
                    answer_text=answer.text,
                    context_hit=context_hit,
                    answer_correct=answer_correct,
                    groundedness=gscore,
                    hallucinated=hallucinated,
                )
            )

        n = len(eval_set)
        return HarnessReport(
            system_name=system.name,
            n_questions=n,
            context_precision=(precision_hits / precision_total) if precision_total else 0.0,
            context_recall=(recall_hits / recall_total) if recall_total else 0.0,
            groundedness_score=(sum(groundedness_scores) / len(groundedness_scores)) if groundedness_scores else 0.0,
            hallucination_rate=(hallucinations / trap_total) if trap_total else 0.0,
            answer_accuracy=(correct_answers / answerable_total) if answerable_total else 0.0,
            abstention_rate=(abstentions / n) if n else 0.0,
            details=details,
        )
