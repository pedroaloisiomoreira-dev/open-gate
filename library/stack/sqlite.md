---
tags: [stack, sqlite]
---

# SQLite no Open Gate

O índice é um SQLite com WAL, `synchronous=NORMAL`, `foreign_keys=ON`, e load_extension para sqlite-vec.

Tabelas: `files` (path, mtime, size), `chunks`, `chunks_fts`, `chunk_vec`, `chunk_vec_map`. Connect cria a pasta do path. `init_schema` é idempotente (IF NOT EXISTS).
