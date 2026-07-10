# Spec funcional — Corpus sintético e eval set

**Módulo:** `src/corpus.py`, `src/eval_set.py`

## `corpus.py`

- Gera ~40 documentos curtos (2-4 frases), simulando políticas internas de
  uma empresa fictícia, em 4 categorias: RH, TI, Financeiro, Operações.
- Cada documento tem `id`, `categoria`, `texto`, e os fatos embutidos são
  determinísticos (seed fixa) — nada de Faker aleatório sem controle, porque
  o eval set depende de saber exatamente qual fato está em qual documento.
- Retorna `list[Document]`.

## `eval_set.py`

- ~30 perguntas respondíveis: pergunta gerada a partir de um fato conhecido
  de um documento específico (`doc_id` de suporte), com a resposta esperada
  extraída do mesmo texto.
- ~10 perguntas-armadilha: pergunta sobre um fato plausível mas que não
  existe em nenhum documento do corpus (ex: pergunta sobre política de
  home office quando o corpus não tem nenhum documento sobre isso).
- Cada item: `{ pergunta, respondivel: bool, doc_id_esperado: str | None, resposta_esperada: str | None }`

## Critério de aceite

- [ ] Determinístico: rodar duas vezes com a mesma seed produz o mesmo corpus/eval_set
- [ ] Nenhuma pergunta-armadilha tem coincidência textual forte com um documento real (checado por similaridade máxima abaixo de um limiar no teste)
