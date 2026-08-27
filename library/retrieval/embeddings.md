---
tags: [retrieval, vectores, embeddings]
---

# Embeddings

Um embedding é um vector float32 que representa um texto. Open Gate usa 768 dimensões.

Documentos: prefixo `search_document: `, truncados a 8000 chars, newlines viram espaço. Queries: `search_query: `. Batch no `index`. `OPEN_GATE_EMBED=hash` usa um bag-of-tokens blake2 normalizado L2 — determinístico, sem download, só para demo/testes.
