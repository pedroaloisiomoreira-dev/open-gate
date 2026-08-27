---
tags: [cursor, pack, working-set]
---

# Working set 256k

Working set é o pacote de notas que cabe no orçamento de contexto. Open Gate usa 256000 tokens por omissão.

Não é a library inteira. `opengate pack "query"` põe hits híbridos primeiro e corta no teto. Library pequena e pediram pack sem query: `opengate pack --tokens 256000`. O agente não deve `cat` de tudo "por se acaso".
