# Open Gate

CLI `opengate` + plugin Cursor. Biblioteca de `.md` com FTS5, vectores e pack até 256k tokens. **Sem MCP.**

## Instalar

```bash
git clone https://github.com/pedroaloisiomoreira-dev/open-gate.git
cd open-gate
./scripts/install.sh
```

Põe `opengate` em `~/.local/bin` e **copia** o plugin para `~/.cursor/plugins/local/open-gate` (o Cursor recusa symlink para fora dessa pasta). Recarrega o Cursor. Depois de editares `plugin/`, volta a correr `./scripts/install.sh`.

O script avisa se `~/.local/bin` não estiver no `PATH`. `rsync` é opcional — sem ele usa `cp`.

## Provar já

```bash
opengate
opengate demo
```

`opengate` sozinho desenha o banner ASCII **OPEN GATE**. `opengate demo` indexa 3 notas de exemplo, faz search e pack, e sai. Não precisa de encher `library/` primeiro. Usa embeddings hash — sem download.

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
opengate index --force
opengate stats
```

Conteúdo: `.md` em `library/`, depois `opengate index`. O índice vive em `~/.config/open-gate/index.db` (fora do git). `index --force` reindexa tudo.

## Search (lista + resposta + related)

`opengate search` é rápido (FTS5; vectores só rerankam paths que o FTS já acertou). Sem hits FTS → `0 hits`. A saída é uma lista compacta (default 5 paths, snippet ≤200).

- **Pergunta** (`o que é`, `como`, `what`, `quem`, `?`, …): se o melhor hit tiver um span extractivo com confiança, imprime `answer` + path. Sem invenção — se os hits não sustentarem, só a lista.
- **related:** tags, headings, tokens distintos e notas irmãs. Próxima `opengate search`, não URLs.
- `--json` devolve `{answer, hits, related}`.

`--precise` alarga o pool e reranka no dispositivo com o cross-encoder ONNX `Xenova/ms-marco-MiniLM-L-6-v2` (~80 MB). No Mac usa CoreML quando der. A primeira chamada pode descarregar o modelo uma vez.

`opengate demo` usa `OPEN_GATE_EMBED=hash` / `OPEN_GATE_RERANK=hash` — sem download.

## Corpus em `library/`

O repo já traz notas em `library/` (Open Gate, retrieval, Cursor, como escrever, receitas, stack). Depois do install:

```bash
opengate index
opengate search "o que é open gate"
opengate pack "search híbrido" --tokens 8000
```

Acrescenta as tuas notas ao lado, com frontmatter `tags` e uma frase `X é Y` no topo. Volta a `opengate index`.

## Testes

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
```

Os testes usam embeddings hash (sem nomic). Python 3.11+.

## Requisitos

- Python 3.11+
- macOS ou Linux (CoreML no Mac quando der)
- Cursor, se quiseres o plugin

MIT. Pedro Aloísio, 2026.

## O que não vai no git

`.venv/` e o índice (`~/.config/open-gate/index.db`). O corpus inicial em `library/` vai no git. Depois do clone: `./scripts/install.sh`, `opengate index`.
