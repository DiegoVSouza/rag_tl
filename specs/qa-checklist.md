# QA Checklist — RAG Trust Layer

- [x] Bate com `specs/00-arquitetura.md` e `specs/01-*.md`/`02-*.md`
- [x] Todo número em README tem fonte rastreável: `results/eval_20260711T025749Z.json`
- [x] Dado real (Customer Support on Twitter, marca AmazonHelp), origem/licença em `data/README.md`
- [x] Baseline e engineered rodaram sobre o mesmo corpus/eval_set na mesma execução
- [x] `requirements.txt` completo — `pip install -r requirements.txt` + `pytest` rodou limpo (9 testes) em venv novo
- [x] README identifica claramente que é exercício de portfólio, não engajamento real
- [x] Sem placeholder falso
- [x] Achado intermediário (limiar sintético não generalizava pro dado real) documentado, não escondido
- [x] Perguntas-armadilha são perguntas reais de clientes (outra marca), não frase inventada — testado (`test_trap_questions_dont_overlap_corpus_strongly`)

## Observação de revisão

Números absolutos de acurácia (33%) são mais modestos que a versão
sintética anterior (75-93%) — isso é esperado e correto: dado real de
conversa de suporte é mais difícil de casar semanticamente que par
pergunta-fato estruturado. O argumento central do case study (taxa de
alucinação 100%→0%) permanece forte e é o que deve ser destacado, não a
acurácia absoluta.
