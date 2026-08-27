---
tags: [opengate, precise, rerank]
---

# Precise e rerank local

`opengate search --precise` (alias `opengate precise`) alarga o pool FTS e reranka no dispositivo com um cross-encoder.

O modelo é `Xenova/ms-marco-MiniLM-L-6-v2` (~80 MB ONNX). No Mac usa CoreML quando der. A primeira chamada pode descarregar o modelo uma vez.

## Quando usar

Usa precise quando a nota certa está no meio de muitas e o search normal a enterra. Não uses precise como default — é mais lento.

## Hash em testes

`OPEN_GATE_RERANK=hash` (ou `OPEN_GATE_EMBED=hash`) não carrega o MiniLM. O score hash mistura cobertura de tokens, Jaccard e TF. Um único candidato devolve 1.0 sem chamar o modelo.

## Pool

O pool precise é `max(128, limit * 16)` chunks FTS, depois 1 path por ficheiro.
