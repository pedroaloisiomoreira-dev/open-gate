# Changelog

## Unreleased

## 0.1.1 — 2026-08-27

- Testes pytest de volta + GitHub Actions
- Config JSON inválido: erro `opengate:` sem traceback
- `read` de uma pasta: `not found` (sem crash)
- `path` / `tags` com query vazia: `empty query`
- `install.sh` funciona sem rsync; avisa se `~/.local/bin` não está no PATH
- `precise`: chunks em batch; `index` apaga vectores em batch
- grep/tags/index saltam ficheiros ilegíveis
- README: URL do repo, Linux, `index --force`, como correr testes
- Corpus inicial em `library/` (~70 notas): Open Gate, retrieval, Cursor, receitas, stack
- `answer` extractiva escolhe o melhor span definicional entre um pool de hits (não só o 1º path visível)
- `é a` (artigo) já não conta como definição; `X é Y` / `é um` / `is a` sim

## 0.1.0 — 2026-08-24

- CLI `opengate`: demo, search, fts, vec, grep, path, tags, read, index, stats, pack (256k)
- Banner ASCII OPEN GATE em `opengate` e `opengate demo`
- Plugin Cursor sem MCP: rules, skill, slash commands, hook de 1 linha
- Índice SQLite FTS5 + sqlite-vec, embeddings nomic-embed-text-v1.5
- Índice: embeddings em batch (float32 directo, CoreML no Mac), knn sem N+1 SELECTs, MiniLM só com ≥2 candidatos
- `search` estilo lista: `answer` extractiva (só se a query for pergunta e os hits sustentarem), hits, `related`
- `--precise` / `opengate precise`: pool maior + rerank local (hash em testes; MiniLM ONNX em produção)
