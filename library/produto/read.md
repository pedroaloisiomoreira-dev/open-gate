---
tags: [opengate, read]
---

# opengate read

`opengate read` imprime um `.md` da library. Default 4000 caracteres (`readChars`). Acima disso corta com `… truncated`.

O path é relativo a `library/`. Absoluto ou `../` fora da library: `opengate: path outside library`. Pasta ou ficheiro em falta: `opengate: not found`. Sem traceback.

## Pipeline

Depois de `opengate search`, faz `read` no path da `answer` ou do 1º hit. Não faças `cat` da library.
