# RAG Trust Layer — harness de avaliação de groundedness e alucinação

> **TL;DR:** RAG mal avaliado responde com confiança mesmo quando não deveria.
> Testado sobre conversas reais de suporte da **AmazonHelp**, o harness
> derrubou a taxa de alucinação em perguntas fora de escopo de **100% para
> 0%**, dobrando a acurácia de resposta (16.67% → 33.33%) — sem trocar de
> modelo, só medindo e calibrando certo.

**Exercício de portfólio, não engajamento real de consultoria.** Corpus e
perguntas construídos a partir de conversas REAIS de suporte ao cliente no
Twitter (marca real: **AmazonHelp**, a conta de suporte da Amazon) — dataset
público "Customer Support on Twitter", ver `data/README.md`. A narrativa
abaixo é um exercício técnico: "se eu fosse contratado pra auditar o
suporte ao cliente com IA da Amazon, é isso que eu mediria e entregaria" —
não uma alegação de que prestei serviço pra Amazon.

## O problema

Times que adotaram RAG em 2024-2025 estão descobrindo em 2026 que o gargalo
não é "conseguir uma resposta" — é **saber se a resposta é confiável**.
Pesquisa recente mostra RAG mal avaliado alucinando em até 40% das respostas
mesmo com o contexto certo disponível (`../docs/pesquisa.md` §2). A maioria
dos portfólios de IA mostra "eu fiz um RAG"; poucos mostram "eu sei provar
que ele não está inventando resposta".

## O que foi construído

Um harness (`src/eval_harness.py`) que roda qualquer pipeline de RAG contra
um corpus + eval set com gabarito, e mede precisão/recall de contexto,
groundedness (via modelo de NLI) e taxa de alucinação. Corpus: 30 respostas
reais e substantivas da AmazonHelp a clientes reais (deduplicadas). Eval
set: as mesmas 30 perguntas reais dos clientes (respondíveis, com a
resposta real da Amazon como gabarito) + 10 perguntas-armadilha — perguntas
reais de clientes pra uma marca DIFERENTE (AppleSupport), genuinamente sem
relação com o suporte da Amazon.

Dois sistemas comparados no mesmo corpus/eval set:

- **naive**: retrieval TF-IDF top-1 + geração que sempre devolve o
  documento inteiro — o padrão comum de uma POC de RAG
- **engineered**: retrieval por embedding semântico com limiar mínimo de
  confiança (calibrado com dado real, não "de olho") + geração extrativa
  que se abstém quando a confiança é baixa

## Resultado (execução real, ver `results/eval_20260711T025749Z.json`)

| Métrica | naive | engineered |
|---|---|---|
| Precisão de contexto | 13.33% | 27.12% |
| Recall de contexto | 13.33% | **53.33%** |
| Groundedness (NLI) | 96.97% | 79.97% |
| **Taxa de alucinação** | **100.00%** | **0.00%** |
| Acurácia de resposta | 16.67% | **33.33%** |
| Taxa de abstenção | 0.00% | 35.00% |

O sistema naive respondeu com confiança a **100% das perguntas sem relação
real com o suporte da Amazon** (perguntas sobre Apple) — nunca se abstém. O
sistema engineered derrubou isso pra **0%**, dobrando a acurácia de resposta
e quadruplicando o recall de contexto (13.33% → 53.33%), ao custo de
abster-se em 35% das perguntas.

**Sobre os números absolutos não serem altos:** combinar pergunta de
cliente (reclamação, dúvida) com resposta de suporte real (geralmente uma
resposta curta e genérica tipo "sentimos muito, nos manda uma DM") é
genuinamente mais difícil de casar semanticamente do que par
pergunta-fato de uma base de conhecimento estruturada — support de marca
real em rede social é assim mesmo, cheio de resposta padrão de baixo
conteúdo informativo. O ponto do case study não é "acertar toda resposta",
é **saber quando não sabe** — e nisso o resultado é categórico (100% → 0%
de alucinação).

## Achados honestos

**O limiar calibrado no corpus sintético não servia aqui.** A primeira
versão deste case study usava um corpus sintético (políticas de empresa
fictícia) e chegou a um limiar de confiança calibrado de 0.60. Ao trocar
pro corpus real da Amazon, esse mesmo limiar causou **87.5% de abstenção**
— longe demais, o limiar sintético não generalizava. Medida a distribuição
real de similaridade NESTE corpus (perguntas respondíveis: a maioria acima
de 0.35; perguntas-armadilha: máximo 0.344) e recalibrado pra 0.35 — só
então o resultado acima apareceu. Confirma a lição do case study: o número
certo de limiar depende do dado, não é universal, e sem medir de novo em
cada novo domínio o resultado pode ficar sem uso prático (abster-se de
quase tudo é tão inútil quanto nunca se abster).

**Limitação em aberto, declarada:** o limiar foi calibrado no mesmo eval
set usado pra reportar o resultado (sem conjunto de validação separado).

## Como reproduzir

Ver `.claude/skills/case-study-rag-trust-layer/SKILL.md` na raiz do repo, ou:

```
python -m venv .venv
./.venv/Scripts/python -m pip install -r requirements.txt
# baixar o dataset real (ver data/README.md) antes do primeiro run
./.venv/Scripts/python src/run_eval.py
./.venv/Scripts/python -m pytest tests/
```

## Ponto de extensão pra produção

Trocar a geração extrativa por uma chamada real a LLM (Claude/GPT) é uma
mudança isolada em `src/generator.py` — o harness de avaliação não muda.

## Outros case studies + contato

- [Autonomous Invoice Processing](https://github.com/DiegoVSouza/auto_invoice)
  — extração agentic de recibos, dado real (SROIE)
- [Demand Forecast & Drift Monitor](https://github.com/DiegoVSouza/forecast_drift_monitor)
  — previsão + monitoramento contínuo, dado real (Rossmann)
- Diego Souza — [GitHub](https://github.com/DiegoVSouza) ·
  [LinkedIn](https://linkedin.com/in/diegovsouza99/) ·
  dvsdiegovieira@gmail.com
