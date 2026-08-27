---
tags: [opengate, path]
---

# opengate path

`opengate path` filtra pelo path relativo à library com glob `fnmatch`.

Aceita glob no path (`produto/*.md`) ou no nome (`*search*`). Query vazia é erro `empty query`.

Não lê o conteúdo — só lista paths. Útil quando já sabes o sítio e queres o relpath exacto para `opengate read`.
