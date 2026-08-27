---
tags: [opengate, search, answer]
---

# Answer extractiva

A caixa `answer` é um span copiado de uma nota, não uma geração. Open Gate não inventa a resposta.

Só corre se `looks_like_question`: a query acaba em `?` ou começa por `o que é`, `como`, `qual`, `what`, `why`, `define`, `explica`, etc.

O span precisa de todos os tokens de conteúdo da query e ganha pontos se for definicional (`X é Y`, `X is a`). Teto 800 caracteres, até 6 linhas de wrap a 200.

Sem confiança: só a lista de hits. Keyword queries (`xylophone-unique-token-9241`) não abrem `answer`.
