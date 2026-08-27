---
tags: [receitas, pytest, stack]
---

# Receita: correr testes

Os testes Open Gate usam pytest e embeddings hash.

```bash
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
```

`OPEN_GATE_EMBED=hash` e `OPEN_GATE_RERANK=hash` vêm do `conftest.py`. Não descarregam nomic. GitHub Actions corre 3.11 e 3.12.
