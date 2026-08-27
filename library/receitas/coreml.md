---
tags: [receitas, macos, vectores]
---

# Receita: CoreML no Mac

No macOS o Open Gate pede `CoreMLExecutionProvider` ao ONNX (embed e rerank). Se falhar, cai para CPU.

Linux usa o default do fastembed (CPU). Não precisas de configurar providers à mão. Primeira corrida de precise/index ainda pode descarregar o modelo.
