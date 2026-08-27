---
tags: [stack, pytest]
---

# pytest

pytest é o runner de testes. Fixture `og_env` cria library tmp, config JSON, e força embed/rerank hash.

Os testes CLI chamam `python -m opengate` em subprocesso para não partilhar estado. `test_plugin.py` só lê ficheiros do plugin (nome, commands, sem mcpServers).
