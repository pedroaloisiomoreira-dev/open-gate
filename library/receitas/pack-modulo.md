---
tags: [receitas, pack]
---

# Receita: pack de um módulo

Para empacotar um tema: `opengate pack "chunking FTS vectores" --tokens 8000` (ou 256000).

Hits híbridos entram primeiro. Controla o teto com `--tokens`. Confirma o cabeçalho `files=` e `truncated=`. Se truncou demais, sobe o orçamento ou aperta a query.
