---
tags: [opengate, vectores, knn]
---

# opengate vec

`opengate vec` é busca só por vectores: knn no sqlite-vec, sem exigir MATCH FTS.

Usa quando a query é parafrástica e o FTS falha o vocabulário exacto. O search default **não** faz isto sozinho — sem FTS devolve `0 hits`. `vec` é o comando explícito de knn.

## Índice

Precisa de `opengate index` com embeddings. Dimensão 768, tabela `chunk_vec`. Distância vira score `1 / (1 + distance)`.

## Embed da query

A query leva o prefixo `search_query: ` (nomic). Documentos no índice levaram `search_document: `.
