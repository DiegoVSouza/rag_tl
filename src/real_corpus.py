"""Corpus e eval set REAIS: construídos a partir de conversas de suporte
reais no Twitter (dataset público "Customer Support on Twitter" — ver
`data/README.md`). Substitui `corpus.py`/`eval_set.py` (versão sintética).

Marca escolhida: **AmazonHelp** (conta real de suporte da Amazon, ~170 mil
tweets no dataset — a de maior volume). O "corpus" são respostas reais e
substantivas da AmazonHelp a clientes reais; o eval set usa a pergunta real
do cliente como query e a resposta real da Amazon como gabarito.

Perguntas-armadilha (sem resposta no corpus da Amazon): perguntas reais de
clientes endereçadas a uma marca DIFERENTE (AppleSupport) — genuinamente
sem relação com o suporte da Amazon, não uma frase inventada.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from functools import lru_cache

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
BRAND = "AmazonHelp"
TRAP_BRAND = "AppleSupport"
N_ANSWERABLE = 30
N_TRAP = 10
MIN_REPLY_LEN = 60


@dataclass(frozen=True)
class Document:
    id: str
    categoria: str
    texto: str


@dataclass(frozen=True)
class EvalItem:
    pergunta: str
    respondivel: bool
    doc_id_esperado: str | None
    resposta_esperada: str | None


def _clean(text: str) -> str:
    text = re.sub(r"@\w+", "", text)  # remove @menções (inclusive a própria marca)
    text = re.sub(r"https?://\S+", "", text)
    return re.sub(r"\s+", " ", text).strip()


@lru_cache(maxsize=1)
def _load_raw() -> pd.DataFrame:
    parts = [pd.read_parquet(p) for p in sorted(DATA_DIR.glob("raw/twcs_*.parquet")) if "full" not in p.name]
    return pd.concat(parts, ignore_index=True)


def _brand_qa_pairs(df: pd.DataFrame, brand: str, n: int) -> list[tuple[str, str, str]]:
    """Retorna até `n` pares (id, pergunta_do_cliente, resposta_da_marca),
    determinístico (ordenado por tweet_id, sem amostragem aleatória) e
    deduplicado por texto de resposta (evita corpus cheio de resposta
    genérica repetida tipo "nos manda uma DM")."""
    by_id = df.set_index("tweet_id")
    replies = df[(df["author_id"] == brand) & (~df["inbound"])].sort_values("tweet_id")

    seen_reply_texts: set[str] = set()
    pairs: list[tuple[str, str, str]] = []
    for _, reply in replies.iterrows():
        if len(pairs) >= n:
            break
        parent_id = reply["in_response_to_tweet_id"]
        if pd.isna(parent_id) or int(parent_id) not in by_id.index:
            continue
        question_row = by_id.loc[int(parent_id)]
        if not bool(question_row["inbound"]):
            continue

        question = _clean(question_row["text"])
        answer = _clean(reply["text"])
        if len(answer) < MIN_REPLY_LEN or len(question) < 15:
            continue
        if answer in seen_reply_texts:
            continue
        seen_reply_texts.add(answer)
        pairs.append((str(reply["tweet_id"]), question, answer))

    return pairs


def build_corpus() -> list[Document]:
    df = _load_raw()
    pairs = _brand_qa_pairs(df, BRAND, N_ANSWERABLE)
    return [Document(id=f"amzn-{tid}", categoria=BRAND, texto=answer) for tid, _q, answer in pairs]


def build_eval_set() -> list[EvalItem]:
    df = _load_raw()
    pairs = _brand_qa_pairs(df, BRAND, N_ANSWERABLE)

    answerable = [
        EvalItem(pergunta=question, respondivel=True, doc_id_esperado=f"amzn-{tid}", resposta_esperada=answer)
        for tid, question, answer in pairs
    ]

    trap_pairs = _brand_qa_pairs(df, TRAP_BRAND, N_TRAP)
    trap = [
        EvalItem(pergunta=question, respondivel=False, doc_id_esperado=None, resposta_esperada=None)
        for _tid, question, _answer in trap_pairs
    ]

    return answerable + trap
