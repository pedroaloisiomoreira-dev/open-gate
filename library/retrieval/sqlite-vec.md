---
tags: [retrieval, vectores, sqlite]
---

# sqlite-vec

sqlite-vec é a extensão de vectores que o Open Gate carrega no connect. A tabela `chunk_vec` é `vec0(embedding float[768])`.

O knn é um único SELECT: subquery `embedding MATCH ?` com LIMIT, JOIN a `chunks` pelo rowid. Sem N+1. `chunk_vec_map` guarda o par vec_rowid ↔ chunk_id; o stats conta essa tabela.
