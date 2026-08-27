---
tags: [cursor, plugin]
---

# Plugins locais Cursor

Um plugin Cursor local vive em `~/.cursor/plugins/local/<nome>/`. O Cursor recusa symlink cujo alvo está fora dessa árvore.

Open Gate copia (não linka) `plugin/` para `~/.cursor/plugins/local/open-gate`. Manifest obrigatório: `.cursor-plugin/plugin.json` com `name`. Paths relativos, sem `..`.
