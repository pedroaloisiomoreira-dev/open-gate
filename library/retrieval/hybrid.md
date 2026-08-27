---
tags: [retrieval, search, hybrid]
---

# Search híbrido FTS + vectores

Search híbrido no Open Gate significa FTS5 como gate e vectores como rerank de paths.

Fluxo: tokens de conteúdo → MATCH AND → pool `max(64, limit*8)` → 1 chunk por path → knn no mesmo pool → RRF só na intersecção FTS. Sem FTS, zero hits, mesmo que o knn tivesse vizinhos.
