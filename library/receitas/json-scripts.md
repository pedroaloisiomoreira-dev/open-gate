---
tags: [receitas, json]
---

# Receita: scripts com --json

Para um script: `opengate search --json "o que é bronze"`.

Parseia `answer.path` se não for null; senão `hits[0].path`. `related` são strings para a próxima query. Não uses JSON no fluxo do agente Cursor — o texto já vem compacto.
