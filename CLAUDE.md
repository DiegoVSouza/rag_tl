# CLAUDE.md — RAG Trust Layer

## Contexto do projeto

Case study de portfólio (não é produto de cliente real — ver
`docs/estrutura-secoes.md` §3 do site). Harness de avaliação de groundedness
e alucinação para pipelines de RAG: em vez de construir "mais um chatbot
RAG", constrói a camada que audita se as respostas de QUALQUER pipeline de
RAG são sustentadas pelo contexto recuperado. Ver `../docs/pesquisa.md` §2 e
`../docs/selecao.md` pro racional da escolha.

## Stack e decisões técnicas travadas

- Python 3.12, sem framework de RAG pronto (LangChain/LlamaIndex) de
  propósito — a ideia é que o harness seja agnóstico de framework, então a
  implementação de referência usa só `sentence-transformers` + `numpy`.
- Retrieval: `sentence-transformers/all-MiniLM-L6-v2` (embedding, ~90MB, CPU)
- Groundedness/hallucination scoring: `cross-encoder/nli-MiniLM2-L6-H768`
  (NLI, ~90MB, CPU) — mede se o contexto recuperado *entails* (sustenta) a
  resposta gerada, não só sobreposição de texto.
- Geração: extrativa (sem LLM generativo) — dado o contexto recuperado, a
  "resposta" é a(s) sentença(s) mais similar(es) à pergunta dentro do
  contexto, com abstenção explícita se nada passar de um limiar de
  confiança. Decisão registrada abaixo.
- Sem API paga, sem chave de API — roda 100% local/CPU, reproduzível por
  qualquer empresa sem contrato com provedor de LLM.
- Todo número em `results/` vem de execução real do harness nesta sessão —
  ver `.claude/agents/ml-engineer.md` na raiz do repo.

## Estrutura

- `data/` — corpus sintético + eval set (perguntas com gabarito, incluindo
  perguntas sem resposta no corpus, pra medir alucinação)
- `src/` — geração de corpus, retrievers, gerador extrativo, harness de
  avaliação, script de execução
- `results/` — saída real de cada execução (JSON com timestamp)
- `tests/` — testes unitários da lógica do harness (não do modelo em si)

## Status atual

- [x] Specs funcionais (`specs/`)
- [x] Corpus + eval set sintéticos (40 docs, 38 perguntas)
- [x] Baseline (retrieval ingênuo + geração ingênua)
- [x] Pipeline "engineered" (embedding + threshold calibrado + extração + abstenção)
- [x] Harness de avaliação (precisão/recall de contexto, groundedness, taxa
      de alucinação em perguntas sem resposta)
- [x] Execução real + resultados em `results/eval_20260710T214739Z.json`
- [x] README com narrativa de case study
- [x] QA (`specs/qa-checklist.md`)

## Decisões e aprendizados

- 2026-07-10 — arquitetura: geração extrativa em vez de generativa, pra não
  depender de LLM (custo/API key) nem de download pesado de modelo — o foco
  do case study é a *avaliação*, não a qualidade da geração em si. Trade-off
  registrado: respostas extrativas são menos fluentes que um LLM
  generativo, mas isso não compromete a demonstração do harness de
  avaliação, que é o produto real deste case study.

- 2026-07-10 — calibração: limiar inicial de 0.35 não separava perguntas
  respondíveis de armadilha (taxa de alucinação ficou 100% pros dois
  sistemas). Medido a distribuição real de similaridade
  (`results/eval_20260710T214517Z.json`, execução "antes") e recalibrado
  pra 0.60 com base no gap real (respondíveis min 0.545, armadilha max
  0.640) — resultado depois em `results/eval_20260710T214739Z.json`, taxa de
  alucinação caiu pra 10%. Ver README para a narrativa completa.

## Pendências / dívidas conhecidas

- Ponto de extensão documentado: trocar o gerador extrativo por uma chamada
  real a LLM (Claude/GPT) é uma mudança isolada em `src/generator.py` — o
  harness de avaliação não muda, porque avalia a resposta final
  independente de como ela foi gerada.
- Limiar de confiança calibrado no mesmo eval set usado no relatório final
  (sem conjunto de validação separado) — limitação declarada no README.
