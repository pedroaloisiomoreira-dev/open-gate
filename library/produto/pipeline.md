---
tags: [opengate, pipeline, plugin]
---

# Pipeline search-then-read

O pipeline default do Open Gate segue `opengate search` → `opengate read` no path certo. Pack 256k só com working set.

1. Localizar: `opengate search "query"`
2. Se houver `answer`, citar o path e `read` essa nota
3. Senão, `read` o 1º hit
4. Precisão: `search --precise` quando a nota certa está no meio
5. `related` = próxima search
6. Pack explícito: `opengate pack "query" --tokens 256000`

Não faças `cat` da library. Não inventar fora do que leste. Português.
