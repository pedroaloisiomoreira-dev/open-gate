---
tags: [opengate, pack, working-set]
---

# opengate pack

`opengate pack` enche um working set até um orçamento de tokens com `.md` da library. Default 256000 tokens (`packTokens`).

A estimativa é 4 caracteres por token. O cabeçalho é `# opengate pack tokens=used/budget files=N truncated=0|1`.

## Ranking

Com query: hits do search híbrido primeiro, resto dos `.md` a seguir, corta no orçamento. Sem query: ordem de path. Query com índice em falta: `opengate: index missing`.

## Quando usar

Pack só quando precisas do working set (ou o utilizador pede pack). Search + read chega para um facto. Library pequena e pediram pack: `opengate pack --tokens 256000`.
