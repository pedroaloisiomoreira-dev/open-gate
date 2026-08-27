---
tags: [opengate, config, env]
---

# Variáveis de ambiente

Open Gate lê estas variáveis de ambiente, todas opcionais.

| Var | Faz |
| --- | --- |
| `OPEN_GATE_CONFIG` | path para um JSON de config (não escreve o default) |
| `OPEN_GATE_LIBRARY_ROOT` | pasta dos `.md` |
| `OPEN_GATE_INDEX_PATH` | SQLite do índice |
| `OPEN_GATE_EMBED=hash` | embeddings blake2, sem nomic |
| `OPEN_GATE_RERANK=hash` | rerank por tokens, sem MiniLM |
| `OPEN_GATE_PYTHON` | python do `install.sh` |

`OPEN_GATE_EMBED=hash` também força rerank hash. Demo e pytest já põem as duas a `hash`.
