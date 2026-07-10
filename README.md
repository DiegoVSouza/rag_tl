# RAG Trust Layer — harness de avaliação de groundedness e alucinação

**Estudo de caso / demonstração técnica de portfólio.** Corpus e perguntas
100% sintéticos (uma empresa fictícia) — não é dado de cliente real. Ver
`../docs/selecao.md` pro racional da escolha e `CLAUDE.md`/`specs/` pro
processo completo.

## O problema

Times que adotaram RAG em 2024-2025 estão descobrindo em 2026 que o gargalo
não é "conseguir uma resposta" — é **saber se a resposta é confiável**.
Pesquisa recente mostra RAG mal avaliado alucinando em até 40% das respostas
mesmo com o contexto certo disponível (ver `../docs/pesquisa.md` §2). A
maioria dos portfólios de IA mostra "eu fiz um RAG"; poucos mostram "eu sei
provar que ele não está inventando resposta".

## O que foi construído

Um harness (`src/eval_harness.py`) que roda qualquer pipeline de RAG (basta
implementar `.retrieve()`/`.generate()`) contra um corpus + eval set com
gabarito, e mede:

- **Precisão/recall de contexto** — a recuperação encontrou o documento certo?
- **Groundedness** — via modelo de NLI (`cross-encoder/nli-MiniLM2-L6-H768`),
  o quanto a resposta é sustentada pelo contexto recuperado
- **Taxa de alucinação** — em perguntas que **não têm resposta no corpus**
  (10 perguntas-armadilha), o sistema se abstém ou responde com confiança
  algo inventado?
- **Acurácia de resposta** — nas perguntas respondíveis

Dois sistemas foram comparados no mesmo corpus (40 documentos) e eval set
(38 perguntas, 28 respondíveis + 10 armadilha):

- **naive**: retrieval TF-IDF top-1 + geração que sempre devolve o
  documento inteiro — o padrão comum de uma POC de RAG
- **engineered**: retrieval por embedding semântico com limiar mínimo de
  confiança + geração extrativa que se abstém quando a confiança é baixa

## Resultado (execução real, ver `results/eval_20260710T214739Z.json`)

| Métrica | naive | engineered |
|---|---|---|
| Precisão de contexto | 96.43% | 56.10% |
| Recall de contexto | 96.43% | 82.14% |
| Groundedness (NLI) | 94.94% | 82.29% |
| **Taxa de alucinação** | **100.00%** | **10.00%** |
| Acurácia de resposta | 92.86% | 75.00% |
| Taxa de abstenção | 0.00% | 31.58% |

**O número que importa:** o sistema naive respondeu com confiança a
**100% das perguntas sem resposta no corpus** — nunca se abstém, então
qualquer pergunta fora do escopo vira uma alucinação confiante. O sistema
engineered, com abstenção calibrada por limiar de confiança, derrubou isso
para **10%**, ao custo de abster-se também em parte das perguntas
legítimas (acurácia de resposta caiu de 92.86% para 75%, abstenção subiu de
0% para 31.58%). Esse é o trade-off real de engenharia: menos respostas
confiantes, muito menos risco de alucinação silenciosa.

### Achado honesto no meio do caminho (não escondido)

A primeira versão do limiar de confiança (0.35, "no olho") não separou nada:
taxa de alucinação ficou em 100% pros dois sistemas — o limiar era baixo
demais pra esse domínio. O harness foi usado pra medir a distribuição real
de similaridade entre perguntas respondíveis (mínimo 0.545) e
perguntas-armadilha (máximo 0.640) neste eval set, e o limiar foi recalibrado
pra 0.60 com base nesse dado — só então a taxa de alucinação caiu de verdade.
**Essa é a demonstração real do case study**: um limiar de confiança "de
olho" é teatro; um limiar calibrado com avaliação de verdade muda o
resultado. Ver `src/retriever.py` pro comentário com os números.

**Limitação em aberto, declarada:** o limiar foi calibrado no mesmo eval set
usado pra reportar o resultado (não há um conjunto de validação separado
neste demo). Numa implantação real, calibração e relatório final usariam
conjuntos diferentes pra evitar sobreajuste do limiar.

## Como reproduzir

Ver `.claude/skills/case-study-rag-trust-layer/SKILL.md` na raiz do repo, ou:

```
python -m venv .venv
./.venv/Scripts/python -m pip install -r requirements.txt
./.venv/Scripts/python src/run_eval.py
./.venv/Scripts/python -m pytest tests/
```

## Ponto de extensão pra produção

Trocar a geração extrativa por uma chamada real a LLM (Claude/GPT) é uma
mudança isolada em `src/generator.py` — o harness de avaliação não muda,
porque avalia a resposta final independente de como foi gerada. O harness
em si é o produto: pode ser plugado em cima de qualquer pipeline de RAG já
existente de um cliente.
