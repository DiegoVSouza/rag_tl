# Spec funcional — Harness de avaliação

**Módulo:** `src/eval_harness.py`, `src/run_eval.py`

## Comportamento

`RagTrustHarness.evaluate(system, eval_set, corpus) -> HarnessReport` roda,
pra cada item do eval set: `system.retrieve(pergunta)` → `system.generate(...)`,
registra o resultado, e agrega as métricas definidas em `specs/00-arquitetura.md`.

`HarnessReport` é serializável em JSON (`results/eval_<timestamp>.json`),
contendo tanto os agregados quanto o detalhe por pergunta (pra auditoria —
dá pra conferir manualmente qualquer número reportado).

## Scoring de groundedness (NLI)

Para cada resposta não-abstida: roda um cross-encoder de NLI
(`cross-encoder/nli-MiniLM2-L6-H768`) com premissa = contexto recuperado
(concatenado) e hipótese = resposta gerada. Score = probabilidade da classe
`entailment`. `groundedness_score` do sistema = média desse score nas
respostas não-abstidas.

## Critério de aceite

- [ ] `run_eval.py` roda os dois sistemas (naive, engineered) e imprime uma
      tabela comparativa no terminal
- [ ] Resultado salvo em `results/` inclui: agregados, detalhe por pergunta,
      timestamp, hash da seed do corpus (pra reprodutibilidade)
- [ ] Testes em `tests/test_harness.py` cobrem o cálculo de cada métrica com
      casos sintéticos pequenos (sem precisar carregar o modelo de NLI)
