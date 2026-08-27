---
tags: [opengate, search, fts]
---

# Search híbrido

`opengate search` é a busca default: FTS5 primeiro, vectores só rerankam paths que o FTS já acertou.

Sem MATCH FTS a saída é `0 hits`. Não despeja knn. Default: 5 paths, snippet ≤200 caracteres.

## Saída

1. `answer` + path — só se a query parecer pergunta e um span extractivo tiver confiança
2. Lista numerada: score, path, snippet
3. `related` — tags, headings, tokens distintos, notas irmãs. Próxima search, não URLs

## Flags

- `--limit N` — quantos paths (default 5)
- `--chars N` — teto do snippet (default 200)
- `--json` — `{answer, hits, related}`
- `--precise` — mesmo formato, rerank local (scores com 4 casas)

## Tokens

Stopwords PT/EN (`o`, `que`, `é`, `what`, `how`, …) saem da query FTS. Tokens com 1 carácter também. `o que é bronze` vira FTS de `bronze`.
