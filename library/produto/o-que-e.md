---
tags: [opengate, cli, plugin]
---

# O que é Open Gate

Open Gate é um CLI `opengate` mais um plugin Cursor que pesquisa uma biblioteca de Markdown com FTS5 e vectores, sem MCP.

A biblioteca vive em `library/`. O índice SQLite vive em `~/.config/open-gate/index.db`, fora do git. Default: `opengate search` → `opengate read`. Pack 256k só para working set.

## Peças

- CLI: search, precise, fts, vec, grep, path, tags, read, index, stats, pack, demo
- Plugin: rules, skill, slash commands, hook de sessão. Sem `mcpServers`
- Índice: FTS5 (BM25) + sqlite-vec (knn). Embeddings nomic-embed-text-v1.5, dimensão 768

## O que não é

Open Gate não é um chatbot e não inventa. Sem MATCH FTS a saída é `0 hits`. A caixa `answer` só aparece se a query for pergunta e um span extractivo nos hits a sustentar.
