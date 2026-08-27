---
tags: [notas, frontmatter, tags]
---

# Frontmatter YAML

Frontmatter é o bloco YAML entre `---` no topo do `.md`. Open Gate lê `tags` daí para `opengate tags` e para `related`.

```yaml
---
tags: [opengate, search]
---
```

Tem de ser um objecto. Uma lista solta (`- a`) não dá tags e não rebenta. Tags string viram lista de um. `related` mostra-as como `tag:nome`.
