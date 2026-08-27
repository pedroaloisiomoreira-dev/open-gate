---
tags: [stack, onnx, vectores]
---

# ONNX Runtime

ONNX Runtime corre os modelos locais. No Darwin o Open Gate pede CoreML + CPU; noutros SO deixa o fastembed escolher.

Não há servidor. A primeira inferência pode ser lenta (load + eventual download Hugging Face). Hash mode não toca no ONNX.
