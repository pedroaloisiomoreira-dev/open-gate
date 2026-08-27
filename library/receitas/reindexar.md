---
tags: [receitas, index]
---

# Receita: reindexar

Depois de escrever notas: `opengate index`. Incremental. Se o search não vê uma nota nova, `opengate index --force` e `opengate stats`.

Mudaste o modelo de embed ou a dim? `--force`. DB corrupta? apaga `~/.config/open-gate/index.db` e index de novo.
