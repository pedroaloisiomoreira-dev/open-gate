#!/bin/sh
set -e
REPO="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
PY="${OPEN_GATE_PYTHON:-}"
if [ -z "$PY" ] || ! command -v "$PY" >/dev/null 2>&1; then
  PY="$(command -v python3)"
fi
if [ ! -d "$REPO/.venv" ]; then
  "$PY" -m venv "$REPO/.venv"
fi
"$REPO/.venv/bin/pip" install -e "$REPO"
mkdir -p "$HOME/.local/bin" "$HOME/.cursor/plugins/local" "$HOME/.config/open-gate"

CFG="$HOME/.config/open-gate/config.json"
if [ ! -f "$CFG" ]; then
  printf '{\n  "libraryRoot": "%s"\n}\n' "$REPO/library" > "$CFG"
fi

PLUGIN_DST="$HOME/.cursor/plugins/local/open-gate"
# Cursor recusa plugins locais cujo path é um symlink para fora de ~/.cursor/plugins/local
if [ -L "$PLUGIN_DST" ]; then
  rm -f "$PLUGIN_DST"
fi
mkdir -p "$PLUGIN_DST"
rsync -a --delete --exclude '.DS_Store' "$REPO/plugin/" "$PLUGIN_DST/"

ln -sfn "$REPO/.venv/bin/opengate" "$HOME/.local/bin/opengate"
echo "installed plugin $PLUGIN_DST (copy of $REPO/plugin)"
echo "Cursor loads the copy at $PLUGIN_DST (not a symlink to the repo)"
echo "installed cli $HOME/.local/bin/opengate -> $REPO/.venv/bin/opengate"
echo "try: opengate demo"
echo "reload Cursor se o plugin ainda nao aparecer"
