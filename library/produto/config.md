---
tags: [opengate, config]
---

# Config Open Gate

A config é JSON em `~/.config/open-gate/config.json`, criada na primeira corrida se faltar.

Campos: `libraryRoot`, `indexPath`, `embedModel`, `embedDim` (768), `defaultLimit` (5), `snippetChars` (200), `readChars` (4000), `packTokens` (256000).

JSON inválido (não-object ou parse error) sai `opengate: invalid config JSON: <path>` com código 1, sem traceback.

## Precedência

1. `OPEN_GATE_LIBRARY_ROOT` / `OPEN_GATE_INDEX_PATH` no ambiente
2. ficheiro `OPEN_GATE_CONFIG` se existir
3. `~/.config/open-gate/config.json`
4. defaults do pacote (`library/` do repo, índice no `~/.config`)

Se `libraryRoot` no JSON apontar para um path que não existe, cai para a library do repo.
