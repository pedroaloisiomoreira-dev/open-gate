---
tags: [retrieval, vectores, nomic]
---

# nomic-embed-text-v1.5

O modelo de embeddings de produção é `nomic-ai/nomic-embed-text-v1.5` via fastembed (ONNX).

Primeira indexação descarrega o modelo. Threads = `os.cpu_count()`. No Darwin tenta `CoreMLExecutionProvider` e cai para CPU. Não uses nomic nos testes — `OPEN_GATE_EMBED=hash`.
