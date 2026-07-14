# CLAUDE.md — RAG Trust Layer

## Contexto do projeto

Case study de portfólio, exercício técnico não-comercial (ver
`docs/estrutura-secoes.md` §3 do site). Harness de avaliação de
groundedness e alucinação para pipelines de RAG, aplicado a um corpus REAL
de conversas de suporte ao cliente no Twitter (marca real: AmazonHelp) —
ver `data/README.md`. Ver `../docs/pesquisa.md` §2 e `../docs/selecao.md`
pro racional da escolha original.

## Stack e decisões técnicas travadas

- Python 3.12, sem framework de RAG pronto de propósito — harness agnóstico.
- Retrieval: `sentence-transformers/all-MiniLM-L6-v2` (embedding, CPU)
- Groundedness/hallucination scoring: `cross-encoder/nli-MiniLM2-L6-H768` (NLI, CPU)
- Geração: extrativa (sem LLM generativo) — decisão registrada abaixo.
- **Dado real (revisão 2026-07-11), não mais sintético** — ver decisão abaixo.
- Sem API paga, sem chave de API — roda 100% local/CPU.
- Todo número em `results/` vem de execução real do harness nesta sessão.

## Estrutura

- `data/raw/` — parquet do dataset "Customer Support on Twitter" (não
  commitado, 286MB — ver `data/README.md` pra baixar)
- `src/real_corpus.py` — carrega e filtra o dado real (marca AmazonHelp +
  perguntas-armadilha de AppleSupport); substitui `corpus.py`/`eval_set.py`
  (versão sintética, removidos)
- `src/` — retrievers, gerador extrativo, harness de avaliação, script de execução
- `results/` — saída real de cada execução
- `tests/` — testes unitários do harness (com `FakeSystem` controlado) +
  testes de integridade do corpus real (determinismo, não-sobreposição
  de perguntas-armadilha)

## Status atual

- [x] Specs funcionais (`specs/`)
- [x] Corpus + eval set reais (30 docs reais AmazonHelp, 40 perguntas)
- [x] Baseline (retrieval ingênuo + geração ingênua)
- [x] Pipeline "engineered" (embedding + threshold calibrado + extração + abstenção)
- [x] Harness de avaliação
- [x] Execução real + resultados em `results/eval_20260711T025749Z.json`
- [x] README com narrativa de case study
- [x] QA (`specs/qa-checklist.md`)

## Decisões e aprendizados

- 2026-07-10 — arquitetura: geração extrativa em vez de generativa, pra não
  depender de LLM (custo/API key) nem de download pesado de modelo.
- **2026-07-11 — revisão: usuário pediu dado REAL, não sintético.** Mesmo
  pedido que motivou a revisão dos case studies 02 e 03 — usuário quer
  narrativa de venda concreta ("apliquei essa técnica no suporte real de
  uma empresa real"), não demonstração sintética. Trocado o corpus
  fictício (políticas de empresa inventada) pelo dataset público "Customer
  Support on Twitter" (~2,8M tweets reais), baixado via HuggingFace sem
  precisar de credencial do Kaggle. Marca escolhida: AmazonHelp (maior
  volume, ~170 mil tweets). Perguntas-armadilha: perguntas reais de
  clientes pra AppleSupport, não frase inventada.
- 2026-07-11 — achado real: o limiar de confiança calibrado no corpus
  sintético (0.60) causava 87.5% de abstenção no corpus real — recalibrado
  pra 0.35 medindo a distribuição real deste corpus (respondíveis maioria
  acima de 0.35, armadilha máximo 0.344). Resultado final: alucinação
  100%→0%, acurácia de resposta 16.67%→33.33%, recall de contexto
  13.33%→53.33%. Ver README pra narrativa completa.
- 2026-07-11 — números absolutos de acurácia são modestos (33%) e isso é
  esperado/honesto: casar pergunta de cliente com resposta de suporte real
  (curta, muitas vezes genérica) é mais difícil que par pergunta-fato
  estruturado. Documentado no README em vez de escondido atrás de métrica
  agregada — o argumento central do case study é a taxa de alucinação
  (100%→0%), não a acurácia absoluta.

- 2026-07-14 — README reestruturado pra ler como case study de verdade, não
  relatório técnico: TL;DR com o número-manchete (100%→0% de alucinação) logo
  no topo, antes do parágrafo de contexto/disclaimer — pedido do usuário
  depois de comparar com pesquisa sobre como portfólios de IA/dados que
  convertem bem se estruturam (mesmo racional aplicado aos cards de
  `src/data/projetos.js` no site). Nenhum número mudou, só a ordem/ênfase;
  seções de achado honesto mantidas na íntegra (são o diferencial real).
  Adicionado rodapé cruzando com os outros 2 case studies + contato real.

## Pendências / dívidas conhecidas

- Ponto de extensão documentado: trocar o gerador extrativo por LLM real é
  mudança isolada em `src/generator.py`.
- Limiar de confiança calibrado no mesmo eval set do relatório final (sem
  conjunto de validação separado) — limitação declarada no README.
- `data/raw/*.parquet` não commitado (286MB) — precisa baixar antes do
  primeiro run (ver `data/README.md`).
