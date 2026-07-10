# QA Checklist — RAG Trust Layer

- [x] Bate com `specs/00-arquitetura.md` e `specs/01-*.md`/`02-*.md`
- [x] Todo número em README tem fonte rastreável: `results/eval_20260710T214739Z.json`
- [x] Baseline e engineered rodaram sobre o mesmo corpus/eval_set na mesma execução
- [x] `requirements.txt` completo — `pip install -r requirements.txt` + `pytest` rodou limpo em venv novo
- [x] README identifica claramente que é estudo de caso com dado sintético
- [x] Sem placeholder falso
- [x] Achado intermediário (limiar mal calibrado) documentado, não escondido

## Observação de revisão

O primeiro resultado (limiar 0.35) mostrava o pipeline "engineered" pior que
o naive em quase tudo — isso foi investigado (não ignorado nem maquiado) e
levou à recalibração do limiar com dado real de similaridade. Ver seção
"Achado honesto no meio do caminho" no README.
