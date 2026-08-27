---
tags: [stack, vectores, fastembed]
---

# fastembed

fastembed é a dependência que carrega os ONNX de embed e rerank. Import é lazy: só quando não estás em modo hash.

`TextEmbedding` para nomic, `TextCrossEncoder` para MiniLM. Falha de providers CoreML → retry sem providers.
