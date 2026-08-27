---
tags: [opengate, cli]
---

# Comandos do CLI opengate

O CLI `opengate` expõe subcomandos de search, leitura, índice e pack. Sem argumentos imprime o banner OPEN GATE e um usage curto.

| Comando | Faz |
| --- | --- |
| `demo` | 3 notas temporárias, embeddings hash, sem nomic |
| `index` | indexar `library/` incremental; `--force` reindexa tudo |
| `search` | hits + answer extractiva + related |
| `search --precise` / `precise` | pool maior + rerank local |
| `fts` | só FTS5 BM25 |
| `vec` | só knn de vectores |
| `grep` | regex nos `.md` |
| `path` | glob no path relativo |
| `tags` | frontmatter `tags` |
| `read` | um ficheiro, teto 4k |
| `pack` | working set até 256k tokens |
| `stats` | ficheiros, chunks, vectores, paths |
| `help` / `--help` | help completo |

Flags comuns nas listas: `--limit`, `--chars`, `--json`.
