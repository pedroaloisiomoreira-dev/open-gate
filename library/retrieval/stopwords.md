---
tags: [retrieval, search, fts]
---

# Stopwords

Stopwords são palavras que o Open Gate tira da query FTS: artigos e interrogativos PT/EN (`o`, `a`, `que`, `é`, `what`, `how`, `define`, `explica`, …) e `md`.

`content_tokens` também descarta tokens com menos de 2 caracteres e duplicados. Se depois disto a query ficar vazia, o CLI responde `empty query`. Por isso `o que é` sozinho não search — falta um termo de conteúdo.
