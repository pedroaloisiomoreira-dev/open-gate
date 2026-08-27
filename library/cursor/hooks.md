---
tags: [cursor, plugin, hooks]
---

# Hook sessionStart

O hook `sessionStart` imprime uma linha: Open Gate, `opengate search` → `read`, pack 256k só com working set, sem MCP.

Ficheiro: `plugin/hooks/session-start.sh`. `hooks.json` aponta `${CURSOR_PLUGIN_ROOT:-.}/hooks/session-start.sh`. É um lembrete, não um índice.
