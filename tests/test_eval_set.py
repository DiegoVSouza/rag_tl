from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.corpus import build_corpus
from src.eval_set import TRAP_QUESTIONS, build_eval_set


def test_eval_set_is_deterministic():
    a = build_eval_set()
    b = build_eval_set()
    assert [i.pergunta for i in a] == [i.pergunta for i in b]


def test_eval_set_has_answerable_and_trap_questions():
    items = build_eval_set()
    assert sum(1 for i in items if i.respondivel) == 28
    assert sum(1 for i in items if not i.respondivel) == len(TRAP_QUESTIONS)


def test_trap_questions_dont_overlap_corpus_strongly():
    """Nenhuma pergunta-armadilha pode ter um documento no corpus com
    similaridade alta demais — senão ela não seria de fato uma armadilha
    (regra de aceite em specs/01-corpus-e-eval-set.md)."""
    corpus = build_corpus()
    vectorizer = TfidfVectorizer().fit([d.texto for d in corpus] + TRAP_QUESTIONS)
    corpus_matrix = vectorizer.transform([d.texto for d in corpus])
    trap_matrix = vectorizer.transform(TRAP_QUESTIONS)

    sims = cosine_similarity(trap_matrix, corpus_matrix)
    max_sim_per_trap = sims.max(axis=1)

    assert all(s < 0.3 for s in max_sim_per_trap), max_sim_per_trap
