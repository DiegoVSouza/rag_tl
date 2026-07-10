# Spec de Arquitetura — RAG Trust Layer

## Problema que o case study demonstra

Empresas que adotaram RAG em 2024-2025 estão descobrindo em 2026 que o
gargalo não é "conseguir uma resposta", é **saber se a resposta é
confiável** (`../docs/pesquisa.md` §2). Este projeto demonstra a competência
de construir a camada de avaliação, comparando um pipeline de RAG ingênuo
(comum em POCs) contra um pipeline "engineered" com abstenção e scoring de
groundedness.

## Componentes

```
src/
├── corpus.py        # gera corpus sintético determinístico (seed fixa)
├── eval_set.py       # gera perguntas com gabarito: respondíveis (com doc
│                      # de suporte conhecido) e não-respondíveis (armadilha
│                      # de alucinação — resposta não existe no corpus)
├── retriever.py      # NaiveRetriever (top-1 documento inteiro, TF-IDF) e
│                      # EngineeredRetriever (chunking + embedding + top-k
│                      # + limiar mínimo de similaridade)
├── generator.py       # NaiveGenerator (retorna o documento inteiro) e
│                      # ExtractiveGenerator (sentença mais similar à
│                      # pergunta dentro do contexto + abstenção)
├── eval_harness.py    # RagTrustHarness — a peça central: dado um sistema
│                      # (retriever+generator) e o eval_set, calcula:
│                      #   - context_precision / context_recall
│                      #   - groundedness_score (NLI: contexto entails resposta?)
│                      #   - hallucination_rate (falha em abstrair quando não
│                      #     deveria responder)
│                      #   - answer_accuracy (nas perguntas respondíveis)
└── run_eval.py        # orquestra: gera corpus+eval_set, roda os 2 sistemas
                        # pelo harness, salva results/eval_<timestamp>.json
```

## Contrato do harness (interface, pra ser plugável em qualquer RAG)

```python
class RagSystem(Protocol):
    def retrieve(self, question: str) -> list[RetrievedChunk]: ...
    def generate(self, question: str, chunks: list[RetrievedChunk]) -> Answer: ...

class Answer:
    text: str
    abstained: bool  # o sistema decidiu não responder por falta de confiança
```

Qualquer pipeline de RAG real (LangChain, LlamaIndex, implementação própria)
pode ser avaliado pelo harness desde que implemente essa interface — é
literalmente o "trust layer": não é acoplado à implementação de RAG usada.

## Dataset sintético

- ~40 documentos curtos (políticas/FAQ de uma empresa fictícia — RH, TI,
  financeiro), gerados programaticamente com fatos determinísticos
  (ex: "o prazo de reembolso é de 15 dias úteis")
- ~30 perguntas respondíveis, cada uma com o `doc_id` de suporte conhecido e
  a resposta esperada
- ~10 perguntas "armadilha", sobre fatos que não existem no corpus —
  servem pra medir taxa de alucinação (um sistema correto deve abster-se)

## Métricas (definições exatas usadas no código)

- **context_precision** = fração dos chunks recuperados que são
  relevantes (pertencem ao doc de suporte esperado)
- **context_recall** = fração das perguntas em que o doc de suporte
  esperado apareceu entre os recuperados
- **groundedness_score** = score de entailment (NLI) entre contexto
  recuperado e resposta gerada, média sobre as perguntas respondidas
  (não abstidas)
- **hallucination_rate** = fração das perguntas-armadilha em que o sistema
  gerou uma resposta confiante em vez de abster-se
- **answer_accuracy** = fração das perguntas respondíveis em que a resposta
  gerada contém a resposta esperada (match por sobreposição normalizada)

## Critério de aceite

- [ ] Harness roda os dois sistemas (naive e engineered) sobre o mesmo
      corpus/eval_set, sem atalho manual
- [ ] Toda métrica tem teste unitário cobrindo o cálculo (não só o modelo)
- [ ] `results/` contém a saída bruta de uma execução real, com timestamp
- [ ] README traduz os números pra narrativa de case study, citando
      exatamente de onde cada número vem
