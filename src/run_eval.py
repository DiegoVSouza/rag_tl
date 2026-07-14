"""Orquestra a execução real do case study: carrega o corpus + eval set
REAIS (conversas de suporte reais no Twitter, ver src/real_corpus.py), roda
os dois sistemas (naive, engineered) pelo harness, imprime tabela
comparativa e salva resultado bruto em results/eval_<timestamp>.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.eval_harness import RagTrustHarness
from src.real_corpus import build_corpus, build_eval_set
from src.systems import EngineeredSystem, NaiveSystem

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"

METRIC_LABELS = [
    ("context_precision", "Precisão de contexto"),
    ("context_recall", "Recall de contexto"),
    ("groundedness_score", "Groundedness (NLI)"),
    ("hallucination_rate", "Taxa de alucinação"),
    ("answer_accuracy", "Acurácia de resposta"),
    ("abstention_rate", "Taxa de abstenção"),
]


def main() -> None:
    t0 = time.time()
    corpus = build_corpus()
    eval_set = build_eval_set()
    harness = RagTrustHarness()

    print(f"Corpus: {len(corpus)} documentos | Eval set: {len(eval_set)} perguntas "
          f"({sum(1 for i in eval_set if i.respondivel)} respondíveis, "
          f"{sum(1 for i in eval_set if not i.respondivel)} armadilha)\n")

    reports = {}
    for system_cls in (NaiveSystem, EngineeredSystem):
        system = system_cls(corpus)
        print(f"Rodando sistema '{system.name}'...")
        report = harness.evaluate(system, corpus, eval_set)
        reports[system.name] = report

    print("\n{:<24} {:>10} {:>10}".format("Métrica", "naive", "engineered"))
    print("-" * 46)
    for key, label in METRIC_LABELS:
        naive_val = getattr(reports["naive"], key)
        eng_val = getattr(reports["engineered"], key)
        print(f"{label:<24} {naive_val:>10.2%} {eng_val:>10.2%}")

    RESULTS_DIR.mkdir(exist_ok=True)
    timestamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    out_path = RESULTS_DIR / f"eval_{timestamp}.json"
    payload = {
        "timestamp_utc": timestamp,
        "corpus_size": len(corpus),
        "eval_set_size": len(eval_set),
        "elapsed_seconds": round(time.time() - t0, 2),
        "reports": {name: r.to_dict() for name, r in reports.items()},
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nResultado bruto salvo em {out_path.relative_to(RESULTS_DIR.parent)}")
    print(f"Tempo total: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
