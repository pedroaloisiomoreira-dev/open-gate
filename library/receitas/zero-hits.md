---
tags: [receitas, search, fts]
---

# Receita: zero hits

`0 hits` significa que o AND FTS não acertou nenhum chunk. Não é knn vazio.

1. Tira palavras extra — o AND é estrito
2. Tira acentos ou deixa-os (`acao` / `ação`)
3. `opengate grep` se for regex/pontuação
4. `opengate vec` se for paráfrase e o índice tiver vectores
5. Confirma `opengate stats` e que indexaste
