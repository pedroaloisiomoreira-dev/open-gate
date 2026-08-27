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
BIN="$HOME/.local/bin"
mkdir -p "$BIN" "$HOME/.cursor/plugins/local" "$HOME/.config/open-gate"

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
if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete --exclude '.DS_Store' "$REPO/plugin/" "$PLUGIN_DST/"
else
  rm -rf "$PLUGIN_DST"
  mkdir -p "$PLUGIN_DST"
  cp -a "$REPO/plugin/." "$PLUGIN_DST/"
fi

ln -sfn "$REPO/.venv/bin/opengate" "$BIN/opengate"
echo "installed plugin $PLUGIN_DST (copy of $REPO/plugin)"
echo "Cursor loads the copy at $PLUGIN_DST (not a symlink to the repo)"
echo "installed cli $BIN/opengate -> $REPO/.venv/bin/opengate"
case ":$PATH:" in
  *":$BIN:"*) ;;
  *) echo "aviso: $BIN nao esta no PATH. acrescenta: export PATH=\"$BIN:\$PATH\"" ;;
esac
echo "try: opengate demo"
echo "depois: opengate index   # corpus em library/"
echo "reload Cursor se o plugin ainda nao aparecer"
