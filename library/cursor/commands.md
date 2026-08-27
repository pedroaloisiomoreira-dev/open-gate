---
tags: [cursor, plugin]
---

# Ficheiros commands/

Cada slash command é um Markdown em `plugin/commands/` com frontmatter `name` e `description`.

O corpo mostra o bash a correr, em geral `opengate <cmd> "$ARGUMENTS"`. `pack` acrescenta `--tokens 256000`. `help` chama `opengate --help`. `open-gate.md` é o router do comando raiz.
