from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from opengate import __version__
from opengate.banner import print_banner, USAGE


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="opengate",
        description="Open Gate — search FTS5 + vectores. Sem MCP.",
    )
    parser.add_argument("--version", action="version", version=f"opengate {__version__}")
    sub = parser.add_subparsers(dest="cmd")

    search_p = sub.add_parser(
        "search", help="hits + resposta extractiva + related"
    )
    _add_list_flags(search_p)
    search_p.add_argument(
        "--precise", action="store_true", help="rerank local (mais preciso)"
    )
    search_p.add_argument("query", nargs="*")

    precise_p = sub.add_parser("precise", help="search com rerank local (cross-encoder)")
    _add_list_flags(precise_p)
    precise_p.add_argument("query", nargs="*")

    fts_p = sub.add_parser("fts", help="só FTS5")
    _add_list_flags(fts_p)
    fts_p.add_argument("query", nargs="*")

    vec_p = sub.add_parser("vec", help="só vectores")
    _add_list_flags(vec_p)
    vec_p.add_argument("query", nargs="*")

    grep_p = sub.add_parser("grep", help="regex sobre os .md")
    _add_list_flags(grep_p)
    grep_p.add_argument("query", nargs="*")

    path_p = sub.add_parser("path", help="glob no path relativo")
    _add_list_flags(path_p)
    path_p.add_argument("query", nargs="*")

    tags_p = sub.add_parser("tags", help="frontmatter tags")
    _add_list_flags(tags_p)
    tags_p.add_argument("query", nargs="*")

    read_p = sub.add_parser("read", help="um ficheiro da library")
    read_p.add_argument("path")
    read_p.add_argument("--chars", type=int, default=None)

    idx_p = sub.add_parser("index", help="indexar library/ incremental")
    idx_p.add_argument("--force", action="store_true")

    pack_p = sub.add_parser(
        "pack", help="encher o contexto até 256k tokens com .md da library"
    )
    pack_p.add_argument("query", nargs="*")
    pack_p.add_argument("--tokens", type=int, default=None)

    sub.add_parser("stats", help="contagens do índice")
    sub.add_parser("demo", help="prova o CLI com 3 notas de exemplo")
    sub.add_parser("help", help="este ecrã")
    return parser


def _add_list_flags(p: argparse.ArgumentParser) -> None:
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--chars", type=int, default=None)
    p.add_argument("--json", action="store_true")


def main(argv: Sequence[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = build_parser()
    if not argv:
        print_banner()
        print(USAGE, end="")
        return 0
    if argv[0] in {"help", "-h", "--help"}:
        print_banner()
        parser.print_help()
        return 0
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        code = e.code
        return 0 if code is None else int(code)

    if args.cmd is None:
        print_banner()
        print(USAGE, end="")
        return 0

    from opengate import commands

    return commands.dispatch(args)


if __name__ == "__main__":
    sys.exit(main())
