"""Combina retriever + generator na interface `RagSystem` que o harness
espera (ver specs/00-arquitetura.md — "Contrato do harness")."""
from __future__ import annotations

from .real_corpus import Document
from .generator import Answer, ExtractiveGenerator, NaiveGenerator
from .retriever import EngineeredRetriever, NaiveRetriever, RetrievedChunk


class NaiveSystem:
    name = "naive"

    def __init__(self, corpus: list[Document]):
        self._retriever = NaiveRetriever(corpus)
        self._generator = NaiveGenerator()

    def retrieve(self, question: str) -> list[RetrievedChunk]:
        return self._retriever.retrieve(question)

    def generate(self, question: str, chunks: list[RetrievedChunk]) -> Answer:
        return self._generator.generate(question, chunks)


class EngineeredSystem:
    name = "engineered"

    def __init__(self, corpus: list[Document]):
        self._retriever = EngineeredRetriever(corpus)
        self._generator = ExtractiveGenerator()

    def retrieve(self, question: str) -> list[RetrievedChunk]:
        return self._retriever.retrieve(question)

    def generate(self, question: str, chunks: list[RetrievedChunk]) -> Answer:
        return self._generator.generate(question, chunks)
