---
name: open-gate
description: >-
  Search/read da library com Open Gate (`opengate search` → `opengate read`).
  Pack 256k só com working set. Sem MCP.
---

# open-gate

A library já traz corpus (pastas `produto/`, `retrieval/`, `cursor/`, `notas/`, `receitas/`, `stack/`). Search aí primeiro.

1. Localizar ou perguntar: `opengate search "query"` → se houver `answer`, citar o path e `opengate read` nessa nota. Senão, o 1º hit.
2. Precisão: `opengate search --precise "query"` quando a nota certa está no meio de muitas.
3. Working set / pack explícito: `opengate pack "query" --tokens 256000`
4. Library pequena e pediram pack: `opengate pack --tokens 256000`
5. Citar paths. Não inventar fora do que leste. `related` = próxima search, não dump 256k.
