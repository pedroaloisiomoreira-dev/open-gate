---
tags: [opengate, cli]
---

# Versão

A versão do Open Gate vive em `cli/opengate/__init__.py` (`__version__`), `pyproject.toml` e `plugin/.cursor-plugin/plugin.json`.

`opengate --version` lê `__version__`. O usage do banner usa a mesma constante. Testes em `tests/test_cli.py` travam o flag `--version`.
