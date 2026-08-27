---
tags: [retrieval, fts, sqlite]
---

# FTS5

FTS5 é a extensão full-text do SQLite que o Open Gate usa para MATCH BM25.

A tabela virtual `chunks_fts` tem colunas `content`, `path`, `heading`, content-sync com `chunks` (rowid = `chunks.id`). Tokenizer `unicode61`. Triggers AFTER INSERT/DELETE mantêm o índice.

Queries vão entre aspas por token (`"bronze" AND "horse"`) para o utilizador não injectar operadores. AND sem hits = `0 hits`, sem OR automático.
