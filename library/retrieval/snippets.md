---
tags: [retrieval, search]
---

# Snippets

O snippet é uma janela de texto à volta do primeiro token da query encontrado no chunk.

40 caracteres antes, 80 depois do match, depois colapsa whitespace e corta em `--chars` (default 200). Sem match no chunk, usa o início do texto. Listagens mostram o snippet na linha seguinte ao path, indentado.
