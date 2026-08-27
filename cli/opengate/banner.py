from opengate import __version__

BANNER = r"""
   ___  ____  _____ _   _     ____    _  _____ _____
  / _ \|  _ \| ____| \ | |   / ___|  / \|_   _| ____|
 | | | | |_) |  _| |  \| |  | |  _  / _ \ | | |  _|
 | |_| |  __/| |___| |\  |  | |_| |/ ___ \| | | |___
  \___/|_|   |_____|_| \_|   \____/_/   \_\_| |_____|
                      OPEN GATE
"""

USAGE = f"""Open Gate {__version__} — FTS5 + vectores. Sem MCP.

  opengate demo                 prova agora (3 notas de exemplo)
  opengate index                indexa library/
  opengate search "…"           hits + resposta extractiva + related
  opengate search --precise "…" rerank local (mais lento)
  opengate pack "…"             working set até 256k
  opengate read path.md         um ficheiro
  opengate stats                contagens

  opengate --help               todos os comandos
"""


def print_banner(file=None) -> None:
    print(BANNER.lstrip("\n"), end="", file=file)
