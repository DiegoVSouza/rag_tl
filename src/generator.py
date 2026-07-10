"""Dois geradores: `NaiveGenerator` (devolve o documento inteiro, nunca se
abstém) e `ExtractiveGenerator` (extrai o trecho mais relevante do contexto
recuperado e se abstém quando a confiança é baixa).

Nenhum dos dois usa um LLM generativo — ver CLAUDE.md, decisão registrada.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .retriever import RetrievedChunk, _embedder


@dataclass(frozen=True)
class Answer:
    text: str
    abstained: bool
    source_doc_ids: list[str] = field(default_factory=list)


ABSTENTION_MESSAGE = "Não encontrei essa informação no contexto disponível."


class NaiveGenerator:
    """Sempre "responde" com o texto do primeiro chunk recuperado, mesmo se
    a recuperação não tiver nada a ver com a pergunta — reproduz a falha
    mais comum de RAG ingênuo: confiança descolada de relevância."""

    def generate(self, question: str, chunks: list[RetrievedChunk]) -> Answer:
        if not chunks:
            # Na prática o NaiveRetriever nunca retorna vazio (sempre dá o
            # top-1), mas o generator cobre o caso pra não quebrar se for
            # usado com outro retriever.
            return Answer(text=ABSTENTION_MESSAGE, abstained=True)
        top = chunks[0]
        return Answer(text=top.text, abstained=False, source_doc_ids=[top.doc_id])


class ExtractiveGenerator:
    """Escolhe, entre os chunks recuperados, o mais similar à pergunta
    (segundo o mesmo espaço de embedding do retriever), e se abstém se a
    melhor similaridade ficar abaixo de `min_score`."""

    def __init__(self, min_score: float = 0.60):
        self.min_score = min_score

    def generate(self, question: str, chunks: list[RetrievedChunk]) -> Answer:
        if not chunks:
            return Answer(text=ABSTENTION_MESSAGE, abstained=True)

        q_emb = _embedder().encode([question], normalize_embeddings=True)[0]
        chunk_embs = _embedder().encode([c.text for c in chunks], normalize_embeddings=True)
        sims = chunk_embs @ q_emb
        best_idx = int(np.argmax(sims))
        best_score = float(sims[best_idx])

        if best_score < self.min_score:
            return Answer(text=ABSTENTION_MESSAGE, abstained=True)

        best = chunks[best_idx]
        return Answer(text=best.text, abstained=False, source_doc_ids=[best.doc_id])
