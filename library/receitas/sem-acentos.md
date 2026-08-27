---
tags: [receitas, fts, unicode]
---

# Receita: search sem acentos

Podes search sem acentos. `opengate fts acao` encontra notas com `ação` por causa do tokenizer unicode61.

Se falhar, tenta a forma acentuada. Evita misturar um termo inexistente no AND — `acao unicornio` volta a zero hits.
