---
tags: [opengate, install, config]
---

# Instalar Open Gate

A instalação do Open Gate clona o repo e corre `./scripts/install.sh`.

```bash
git clone https://github.com/pedroaloisiomoreira-dev/open-gate.git
cd open-gate
./scripts/install.sh
opengate index
```

O script cria `.venv`, instala o CLI em `~/.local/bin/opengate`, escreve `~/.config/open-gate/config.json` se faltar, e **copia** o plugin para `~/.cursor/plugins/local/open-gate`. O Cursor recusa symlink para fora dessa pasta.

## PATH

Se `~/.local/bin` não estiver no PATH, o script avisa. Acrescenta `export PATH="$HOME/.local/bin:$PATH"`.

## rsync

`rsync` é opcional. Sem ele o install usa `cp -a`.

## Depois de editar plugin/

Volta a correr `./scripts/install.sh` e recarrega o Cursor.
