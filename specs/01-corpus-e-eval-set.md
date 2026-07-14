# Spec funcional — Corpus e eval set reais

**Módulo:** `src/real_corpus.py`

## `build_corpus()`

- Filtra o dataset real "Customer Support on Twitter" (ver `data/README.md`)
  pra respostas da marca `AmazonHelp` que sejam substantivas (>= 60
  caracteres) e deduplicadas por texto (evita corpus cheio de resposta
  genérica repetida)
- Determinístico dado o arquivo de dados fixo: ordenado por `tweet_id`, sem
  amostragem aleatória
- Retorna `list[Document]` (mesma forma que a versão sintética anterior —
  `id`, `categoria`, `texto`)

## `build_eval_set()`

- 30 perguntas respondíveis: a pergunta REAL do cliente que gerou cada
  resposta do corpus (via `in_response_to_tweet_id`), com a resposta real
  como gabarito
- 10 perguntas-armadilha: perguntas reais de clientes endereçadas à marca
  `AppleSupport` (não `AmazonHelp`) — real, não fato inventado
- Cada item: `{ pergunta, respondivel: bool, doc_id_esperado: str | None, resposta_esperada: str | None }`

## Critério de aceite

- [ ] Determinístico: rodar duas vezes sobre o mesmo arquivo de dados
      produz o mesmo corpus/eval_set, texto a texto
- [ ] Nenhum documento duplicado no corpus
- [ ] Nenhuma pergunta-armadilha tem coincidência textual forte com um
      documento do corpus (checado por similaridade TF-IDF máxima abaixo de
      um limiar no teste)
- [ ] Todo `doc_id_esperado` de pergunta respondível existe de fato no corpus
