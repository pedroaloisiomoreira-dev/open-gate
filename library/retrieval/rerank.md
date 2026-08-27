---
tags: [retrieval, rerank, precise]
---

# Cross-encoder rerank

Rerank é reler o par (query, documento) com um cross-encoder e dar um score. Open Gate faz isto só no modo precise.

Modelo: `Xenova/ms-marco-MiniLM-L-6-v2`. Textos cortados a 1500 chars. Logits passam por sigmoid limitado a ±30. Um único documento devolve 1.0 sem carregar o modelo.
