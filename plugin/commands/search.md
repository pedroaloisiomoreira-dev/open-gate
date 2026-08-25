---
name: search
description: Busca estilo lista — hits, resposta extractiva se couber, related. Sem MCP.
argument-hint: <query>
---

# /open-gate:search

```bash
opengate search "$ARGUMENTS"
```

Pergunta na library: lê a linha `answer` (se existir) e faz `opengate read` no path citado. Palavras em `related` são a próxima search. Pack 256k só para working set.

Precisão extra: `opengate search --precise "$ARGUMENTS"`.
