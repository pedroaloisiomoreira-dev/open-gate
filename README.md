# Open Gate

CLI `opengate` + plugin Cursor. Biblioteca de `.md` com FTS5, vectores e pack até 256k tokens. **Sem MCP.**

## Instalar

```bash
git clone https://github.com/<seu-user>/open-gate.git
cd open-gate
./scripts/install.sh
```

Põe `opengate` em `~/.local/bin` e **copia** o plugin para `~/.cursor/plugins/local/open-gate` (o Cursor recusa symlink para fora dessa pasta). Recarrega o Cursor. Depois de editares `plugin/`, volta a correr `./scripts/install.sh`.

## Provar já

```bash
opengate
opengate demo
```

`opengate` sozinho desenha o banner ASCII **OPEN GATE**. `opengate demo` indexa 3 notas de exemplo, faz search e pack, e sai. Não precisa de encher `library/` primeiro.

## Slash commands (Cursor)

| Comando | Faz |
| --- | --- |
| `/open-gate` | `opengate search` da query (sem query → `--help`) |
| `/open-gate:demo` | prova o CLI |
| `/open-gate:pack` | working set até 256k |
| `/open-gate:search` | hits + `answer` extractiva (se couber) + `related` |
| `/open-gate:precise` | o mesmo, com rerank local |
| `/open-gate:fts` | só FTS5 |
| `/open-gate:vec` | só vectores |
| `/open-gate:grep` | regex |
| `/open-gate:path` | glob de ficheiro |
| `/open-gate:tags` | frontmatter `tags` |
| `/open-gate:read` | um `.md` (teto 4k) |
| `/open-gate:index` | indexar `library/` |
| `/open-gate:stats` | contagens |
| `/open-gate:help` | `opengate --help` |

## CLI

```bash
opengate demo
opengate pack "metal 4" --tokens 256000
opengate pack --tokens 256000
opengate search "o que é metal 4"
opengate search --precise "metal 4"
opengate fts "…"
opengate vec "…"
opengate grep 'regex'
opengate path '*nota*'
opengate tags metal
opengate read topic/nota.md
opengate index
opengate stats
```

Conteúdo: `.md` em `library/`, depois `opengate index`. O índice vive em `~/.config/open-gate/index.db` (fora do git).

## Search (lista + resposta + related)

`opengate search` é rápido (FTS5; vectores só rerankam paths que o FTS já acertou). Sem hits FTS → `0 hits`. A saída é uma lista compacta (default 5 paths, snippet ≤200).

- **Pergunta** (`o que é`, `como`, `what`, `quem`, `?`, …): se o melhor hit tiver um span extractivo com confiança, imprime `answer` + path. Sem invenção — se os hits não sustentarem, só a lista.
- **related:** tags, headings, tokens distintos e notas irmãs. Próxima `opengate search`, não URLs.
- `--json` devolve `{answer, hits, related}`.

`--precise` alarga o pool e reranka no dispositivo com o cross-encoder ONNX `Xenova/ms-marco-MiniLM-L-6-v2` (~80 MB, via fastembed já no venv). Sem CUDA; Apple Silicon usa ONNX. A primeira chamada pode descarregar o modelo uma vez (cache do fastembed).

Testes e `opengate demo` usam `OPEN_GATE_EMBED=hash` e/ou `OPEN_GATE_RERANK=hash` — scorer lexical, sem download.

## Requisitos

- Python 3.11+
- macOS (testado no Apple Silicon)
- Cursor, se quiseres o plugin

MIT. Pedro Aloísio, 2026.

## O que não vai no git

`.venv/`, o índice (`~/.config/open-gate/index.db`) e as tuas notas em `library/` (só entra o README placeholder). Depois do clone: `./scripts/install.sh`, `.md` em `library/`, `opengate index`.

```bash
gh repo create open-gate --public --source=. --remote=origin --push
```
