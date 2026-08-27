---
tags: [stack, python]
---

# Python no Open Gate

Open Gate exige Python 3.11+. O pacote instala-se editável a partir da raiz: `pip install -e .` com `tool.setuptools.packages.find` em `cli/`.

Entry point: `opengate = opengate.__main__:main`. Extra `dev`: pytest. `pythonpath` de testes = `cli`.
