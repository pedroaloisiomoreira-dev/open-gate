---
tags: [opengate, tags, frontmatter]
---

# opengate tags

`opengate tags` filtra `.md` cujo frontmatter YAML tem a tag pedida.

O frontmatter é o bloco `---` no topo. `tags` pode ser lista (`[opengate, search]`) ou string. A comparação é case-insensitive. Frontmatter que não é um dict (ex. uma lista) é ignorado, sem crash.

Query vazia é `empty query`. Não usa o índice SQLite — lê os ficheiros.
