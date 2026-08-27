---
tags: [opengate, json, cli]
---

# Saída JSON

`opengate search --json` e `precise --json` devolvem um objecto `{answer, hits, related}`.

`answer` é `null` ou `{text, path}`. `hits` é lista `{score, path, snippet}`. `related` é lista de strings.

Os outros list commands (`fts`, `vec`, `grep`, `path`, `tags`) com `--json` devolvem só a lista de hits, sem `answer`.

Serve para scripts. O agente no Cursor usa o texto por omissão.
