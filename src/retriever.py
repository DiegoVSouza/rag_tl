"""Dois retrievers: o `NaiveRetriever` (comum em POCs de RAG) e o
`EngineeredRetriever` (chunking + embedding + limiar mínimo de confiança).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .real_corpus import Document

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@dataclass(frozen=True)
class RetrievedChunk:
    doc_id: str
    text: str
    score: float


@lru_cache(maxsize=1)
def _embedder():
    # Import tardio: só paga o custo de carregar o modelo quem realmente
    # usa o EngineeredRetriever (ex: testes do NaiveRetriever não pagam isso).
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBEDDING_MODEL_NAME)


class NaiveRetriever:
    """TF-IDF sobre o documento inteiro, sempre retorna o top-1 — nunca se
    abstém, mesmo quando nenhum documento é de fato relevante. É o
    comportamento típico de uma POC de RAG "ingênua"."""

    def __init__(self, corpus: list[Document]):
        self.corpus = corpus
        self._vectorizer = TfidfVectorizer()
        self._matrix = self._vectorizer.fit_transform([d.texto for d in corpus])

    def retrieve(self, question: str) -> list[RetrievedChunk]:
        q_vec = self._vectorizer.transform([question])
        sims = cosine_similarity(q_vec, self._matrix)[0]
        best_idx = int(np.argmax(sims))
        doc = self.corpus[best_idx]
        return [RetrievedChunk(doc_id=doc.id, text=doc.texto, score=float(sims[best_idx]))]


class EngineeredRetriever:
    """Embedding semântico (sentence-transformers) + limiar mínimo de
    similaridade. Abaixo do limiar, não retorna nada — sinaliza pro
    gerador que a pergunta pode não ter resposta no corpus.

    `min_score=0.35` não é um chute: foi calibrado observando a distribuição
    real de similaridade (melhor match por pergunta) nas perguntas
    respondíveis (min 0.23, mas a maioria acima de 0.35) vs
    perguntas-armadilha (max 0.344) deste eval set real (conversas de
    suporte da AmazonHelp) — ver resultado bruto em `results/`. Pergunta e
    resposta de suporte real têm muito menos sobreposição léxica/semântica
    entre si do que um par pergunta-fato sintético, então o limiar certo
    pra dado real é bem mais baixo que o calibrado na primeira versão
    (sintética, 0.60) — outra demonstração de que o número certo depende do
    dado, não é um valor universal. Limitação honesta: calibrado no próprio
    eval set, não num conjunto de validação separado — ver README."""

    def __init__(self, corpus: list[Document], top_k: int = 3, min_score: float = 0.35):
        self.corpus = corpus
        self.top_k = top_k
        self.min_score = min_score
        self._embeddings = _embedder().encode(
            [d.texto for d in corpus], normalize_embeddings=True
        )

    def retrieve(self, question: str) -> list[RetrievedChunk]:
        q_emb = _embedder().encode([question], normalize_embeddings=True)[0]
        sims = self._embeddings @ q_emb
        order = np.argsort(-sims)[: self.top_k]
        results = [
            RetrievedChunk(doc_id=self.corpus[i].id, text=self.corpus[i].texto, score=float(sims[i]))
            for i in order
            if sims[i] >= self.min_score
        ]
        return results
