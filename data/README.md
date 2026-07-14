# Dados — Customer Support on Twitter (real)

**Fonte:** dataset público "Customer Support on Twitter" — ~2,8 milhões de
tweets reais de suporte ao cliente de marcas grandes reais (Amazon, Apple,
Uber, Spotify, Delta, Tesco, American Airlines, T-Mobile, Comcast, British
Airways...). Espelho público sem precisar de conta/API do Kaggle:
`https://huggingface.co/datasets/SunidhiSriram/twcs` — mesmos dados
publicados em `https://www.kaggle.com/datasets/thoughtvector/customer-support-on-twitter`.

**Como baixar (não commitado no repo — 286MB, grande demais pra git):**

```
curl -sL "https://huggingface.co/datasets/SunidhiSriram/twcs/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet" -o data/raw/twcs_0.parquet
curl -sL "https://huggingface.co/datasets/SunidhiSriram/twcs/resolve/refs%2Fconvert%2Fparquet/default/train/0001.parquet" -o data/raw/twcs_1.parquet
```

**Marca escolhida:** `AmazonHelp` (conta real de suporte da Amazon no
Twitter, ~170 mil tweets no dataset — a de maior volume entre as marcas
presentes). Corpus = respostas reais e substantivas da AmazonHelp a
clientes reais (deduplicadas, sem resposta genérica repetida). Eval set =
pergunta real do cliente + resposta real da Amazon como gabarito.

**Perguntas-armadilha:** perguntas reais de clientes endereçadas a
`AppleSupport` (marca diferente) — sem relação genuína com o suporte da
Amazon, não uma frase inventada. Ver `src/real_corpus.py`.

**Licença:** dataset público de pesquisa (Kaggle/HuggingFace), uso livre
para fins educacionais/portfólio (não comercial). Tweets de clientes já
vêm anonimizados pelo dataset original (author_id do cliente é um ID
anônimo, não o @ real); apenas as contas de suporte das marcas (que são
públicas por natureza) mantêm o handle real.
