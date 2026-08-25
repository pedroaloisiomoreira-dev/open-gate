# Changelog

## Unreleased

- Índice: embeddings em batch (float32 directo, CoreML no Mac), knn sem N+1 SELECTs, MiniLM só com ≥2 candidatos
- `search` estilo lista: `answer` extractiva (só se a query for pergunta e os hits sustentarem), hits, `related`
- `--precise` / `opengate precise`: pool maior + rerank local (hash em testes; MiniLM ONNX em produção)

## 0.1.0 — 2026-08-24

- CLI `opengate`: demo, search, fts, vec, grep, path, tags, read, index, stats, pack (256k)
- Banner ASCII OPEN GATE em `opengate` e `opengate demo`
- Plugin Cursor sem MCP: rules, skill, slash commands, hook de 1 linha
- Índice SQLite FTS5 + sqlite-vec, embeddings nomic-embed-text-v1.5
