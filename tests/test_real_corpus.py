"""Testes do corpus/eval set REAL (conversas de suporte reais no Twitter —
ver src/real_corpus.py). Precisa dos parquet em data/raw/ (ver
data/README.md); roda rápido porque não carrega nenhum modelo, só pandas."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.real_corpus import N_ANSWERABLE, N_TRAP, build_corpus, build_eval_set


def test_corpus_and_eval_set_are_deterministic():
    a = build_corpus()
    b = build_corpus()
    assert [d.texto for d in a] == [d.texto for d in b]

    ea = build_eval_set()
    eb = build_eval_set()
    assert [i.pergunta for i in ea] == [i.pergunta for i in eb]


def test_corpus_has_no_duplicate_documents():
    corpus = build_corpus()
    textos = [d.texto for d in corpus]
    assert len(textos) == len(set(textos))


def test_eval_set_has_expected_answerable_and_trap_counts():
    items = build_eval_set()
    assert sum(1 for i in items if i.respondivel) == N_ANSWERABLE
    assert sum(1 for i in items if not i.respondivel) == N_TRAP


def test_answerable_ground_truth_doc_exists_in_corpus():
    corpus_ids = {d.id for d in build_corpus()}
    for item in build_eval_set():
        if item.respondivel:
            assert item.doc_id_esperado in corpus_ids


def test_trap_questions_dont_overlap_corpus_strongly():
    """Perguntas-armadilha são perguntas reais de clientes pra outra marca
    (AppleSupport) — não deveriam ter alta similaridade textual com as
    respostas reais da AmazonHelp no corpus."""
    corpus = build_corpus()
    eval_set = build_eval_set()
    trap_questions = [i.pergunta for i in eval_set if not i.respondivel]

    vectorizer = TfidfVectorizer().fit([d.texto for d in corpus] + trap_questions)
    corpus_matrix = vectorizer.transform([d.texto for d in corpus])
    trap_matrix = vectorizer.transform(trap_questions)

    sims = cosine_similarity(trap_matrix, corpus_matrix)
    max_sim_per_trap = sims.max(axis=1)

    assert all(s < 0.5 for s in max_sim_per_trap), max_sim_per_trap
