---
tags: [retrieval, search, rrf]
---

# Reciprocal Rank Fusion

RRF é a fusão de rankings do search híbrido. Open Gate usa `score += 1 / (60 + rank)` com K=60.

Só paths que o FTS já devolveu recebem o termo vectorial. Um path que o knn adora mas o FTS não viu **não entra**. Sem hits FTS, RRF nem corre — `0 hits`.
