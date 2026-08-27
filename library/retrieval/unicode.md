---
tags: [retrieval, fts, unicode]
---

# Unicode e acentos

O tokenizer FTS5 `unicode61` trata acentos latinos simples. `acao` encontra `ação`. `opengate fts ação` também acerta.

A regex de tokens do CLI é `[^\W_]+` (unicode). Hífens partem: `xylophone-unique-token-9241` vira quatro tokens AND no mesmo chunk — as samples do demo estão feitas para isso.
