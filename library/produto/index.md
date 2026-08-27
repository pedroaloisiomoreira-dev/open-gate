---
tags: [opengate, index, sqlite]
---

# opengate index

`opengate index` indexa `library/**/*.md` no SQLite: chunks, FTS5 e vectores. Incremental por mtime e size. `--force` reindexa tudo.

Ficheiros desaparecidos saem do índice (`removed`). Ficheiros ilegíveis são saltados com `opengate: skip …` no stderr. Zero `.md`: `opengate: 0 files`.

## Chunks

Markdown parte-se por headings ATX (`#` … `######`). Corpo >1200 caracteres parte-se com overlap 200. Cada chunk tem `path`, `chunk_index`, `heading`, `content`.

## Vectores

Embeddings em batch, float32, dim 768. No Mac o ONNX tenta CoreML. `OPEN_GATE_EMBED=hash` evita o nomic (demo e testes).

## Onde vive

`~/.config/open-gate/index.db` por omissão. WAL, foreign keys, sqlite-vec carregado.
