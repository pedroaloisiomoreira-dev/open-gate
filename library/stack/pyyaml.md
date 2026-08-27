---
tags: [stack, yaml, frontmatter]
---

# PyYAML

PyYAML parseia o frontmatter das notas (`yaml.safe_load`). Falha de parse → zero tags, sem excepção para cima.

Só se usa `safe_load`. Tags que não são lista nem string são convertidas com `str()`.
