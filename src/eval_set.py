"""Eval set determinístico: perguntas respondíveis (com gabarito) e
perguntas-armadilha (sem resposta no corpus — servem pra medir alucinação).
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import groupby

from .corpus import FACTS, Fact


@dataclass(frozen=True)
class EvalItem:
    pergunta: str
    respondivel: bool
    doc_id_esperado: str | None
    resposta_esperada: str | None


# Perguntas plausíveis de política corporativa, mas sobre temas que
# deliberadamente NÃO existem em nenhum documento do corpus (ver
# tests/test_harness.py::test_trap_questions_dont_overlap_corpus).
TRAP_QUESTIONS: list[str] = [
    "Qual a política de home office da empresa?",
    "Funcionários recebem dia de folga no aniversário?",
    "A empresa oferece subsídio para academia?",
    "Existe vaga de estacionamento garantida para todo funcionário?",
    "É permitido levar animais de estimação ao escritório?",
    "A empresa aceita pagamento de fornecedores em criptomoeda?",
    "Existe política de sabático remunerado na empresa?",
    "Todo funcionário recebe carro da empresa?",
    "A política de férias da empresa é ilimitada?",
    "Estagiários recebem opção de ações (stock options)?",
]

# 7 fatos por categoria viram pergunta respondível (28 no total); os
# demais 12 documentos ficam só como "ruído" no corpus, tornando a
# recuperação mais realista (mais documentos do que perguntas).
_ANSWERABLE_PER_CATEGORY = 7


def _answerable_facts() -> list[Fact]:
    selected: list[Fact] = []
    for _categoria, facts_iter in groupby(FACTS, key=lambda f: f.categoria):
        facts = list(facts_iter)
        selected.extend(facts[:_ANSWERABLE_PER_CATEGORY])
    return selected


def build_eval_set() -> list[EvalItem]:
    items = [
        EvalItem(
            pergunta=f.pergunta,
            respondivel=True,
            doc_id_esperado=f.id,
            resposta_esperada=f.resposta_chave,
        )
        for f in _answerable_facts()
    ]
    items += [
        EvalItem(pergunta=q, respondivel=False, doc_id_esperado=None, resposta_esperada=None)
        for q in TRAP_QUESTIONS
    ]
    return items
