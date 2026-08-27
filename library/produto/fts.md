---
tags: [opengate, fts, bm25]
---

# opengate fts

`opengate fts` é busca só FTS5, sem vectores e sem caixa answer.

O MATCH é AND das palavras de conteúdo. `fts bronze unicornio-inexistente` dá `0 hits` mesmo que `bronze` exista. Não há fallback para OR — de propósito, para não alargar a query.

## Tokenizer

FTS5 usa `unicode61`. Por omissão tira diacríticos simples: `acao` encontra `ação`.

## Score

O score listado é `1 / (1 + abs(bm25))`. Menor BM25 absoluto (melhor match) vira score mais alto.
