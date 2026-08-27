---
tags: [opengate, grep]
---

# opengate grep

`opengate grep` corre regex sobre o texto dos `.md` da library, case-insensitive, sem índice.

Regex inválida (ex. `[`) sai com `opengate: invalid regex` e código 1, sem traceback. Ficheiros ilegíveis são saltados.

## Vs FTS

grep encontra pontuação e padrões que o tokenizer FTS parte. FTS é melhor para palavras. grep não usa vectores nem answer.
