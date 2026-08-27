---
tags: [opengate, plugin, cursor]
---

# Plugin Cursor Open Gate

O plugin Cursor do Open Gate vive em `~/.cursor/plugins/local/open-gate` (cópia, não symlink). Sem MCP.

Manifest: `plugin/.cursor-plugin/plugin.json` (`name`: `open-gate`). Componentes: `rules/`, `skills/`, `commands/`, `hooks/`.

## Instalação

`./scripts/install.sh` faz rsync/cp com `--delete`. Editar `plugin/` no repo não chega — volta a instalar e recarrega o Cursor. Symlink para fora de `~/.cursor/plugins/local` é recusado.

## Rule alwaysApply

A rule `open-gate.mdc` aplica-se sempre: search/read primeiro, pack só com working set, português, não inventar fora do que leste.
