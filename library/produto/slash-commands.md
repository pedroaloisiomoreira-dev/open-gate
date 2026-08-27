---
tags: [opengate, plugin, cursor]
---

# Slash commands Open Gate

Os slash commands do plugin chamam o CLI `opengate` no terminal.

`/open-gate` sem query mostra help. Com uma frase vira `opengate search`. Subcomandos (`demo`, `index`, `stats`, `search`, `precise`, `pack`, `read`, …) passam ao CLI.

Os outros: `/open-gate:search`, `:precise`, `:pack`, `:fts`, `:vec`, `:grep`, `:path`, `:tags`, `:read`, `:index`, `:stats`, `:help`, `:demo`.

`$ARGUMENTS` vai entre aspas para a query sobreviver a espaços.
