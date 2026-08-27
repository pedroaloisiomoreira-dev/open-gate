---
tags: [retrieval, fts, search]
---

# AND sem fallback OR

O MATCH FTS no Open Gate usa AND. Não há fallback para OR.

`bronze` acerta a nota do cavalo. `bronze unicornio-inexistente` dá `0 hits`. Isto evita listas gigantes por uma palavra comum. Se uma query multi-termo falhar, parte-a e search o termo raro.
