---
tags: [opengate, erros, cli]
---

# Erros do CLI

Os erros do Open Gate vão para stderr com prefixo `opengate:` e código 1. Não devem imprimir Traceback.

| Mensagem | Quando |
| --- | --- |
| `unknown command` | subcomando desconhecido |
| `index missing. run: opengate index` | search/stats/pack-com-query sem DB |
| `0 files in {root}` | library sem `.md` |
| `path outside library` | `read` a sair da pasta |
| `not found` | ficheiro em falta ou pasta |
| `empty query` | search/fts/vec/grep/path/tags sem tokens |
| `invalid regex` | grep com padrão ilegal |
| `invalid config JSON` | config que não parseia |

Operadores FTS sozinhos (`AND`, `OR`) não rebentam o processo.
