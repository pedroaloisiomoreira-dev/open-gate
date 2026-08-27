from __future__ import annotations

import json
import sys

from opengate.config import Config, ConfigError, ensure_config_file, load_config
from opengate.db import connect, init_schema
from opengate.format import (
    ERR_BAD_REGEX,
    ERR_EMPTY_QUERY,
    ERR_NO_FILES,
    ERR_NO_INDEX,
    ERR_NOT_FOUND,
    ERR_OUTSIDE,
    ERR_UNKNOWN,
    hits_text,
    index_text,
    serp_json,
    serp_text,
    stats_text,
)
from opengate.index import index_library
from opengate.pack import pack_library
from opengate.read import OutsideLibrary, read_file
from opengate.search import (
    InvalidRegex,
    fts_search,
    grep_search,
    hybrid_search,
    path_search,
    precise_search,
    query_tokens,
    tags_search,
    vec_search,
)
from opengate.serp import build_serp


def dispatch(args) -> int:
    if args.cmd == "demo":
        from opengate.demo import run_demo

        return run_demo()
    try:
        cfg = load_config()
    except ConfigError as e:
        print(str(e), file=sys.stderr)
        return 1
    ensure_config_file(cfg)
    cmd = args.cmd
    if cmd == "index":
        return _index(cfg, bool(args.force))
    if cmd == "pack":
        query = " ".join(args.query) if args.query else ""
        tokens = args.tokens if args.tokens is not None else cfg.pack_tokens
        return _pack(cfg, query, tokens)
    if cmd == "stats":
        return _stats(cfg)
    if cmd == "read":
        chars = args.chars if args.chars is not None else cfg.read_chars
        return _read(cfg, args.path, chars)
    if cmd == "search" and getattr(args, "precise", False):
        cmd = "precise"
    if cmd in {"search", "precise", "fts", "vec", "grep", "path", "tags"}:
        query = " ".join(args.query)
        limit = args.limit if args.limit is not None else cfg.default_limit
        chars = args.chars if args.chars is not None else cfg.snippet_chars
        return _list(cfg, cmd, query, limit, chars, bool(args.json))
    print(ERR_UNKNOWN, file=sys.stderr)
    return 1


def _index(cfg: Config, force: bool) -> int:
    md = list(cfg.library_root.rglob("*.md"))
    if not md:
        print(ERR_NO_FILES.format(root=cfg.library_root), file=sys.stderr)
        return 1
    indexed, skipped, removed = index_library(cfg, force=force)
    sys.stdout.write(index_text(indexed, skipped, removed))
    return 0


def _require_index(cfg: Config) -> bool:
    if not cfg.index_path.is_file():
        print(ERR_NO_INDEX, file=sys.stderr)
        return False
    return True


def _pack(cfg: Config, query: str, tokens: int) -> int:
    md = list(cfg.library_root.rglob("*.md"))
    if not md:
        print(ERR_NO_FILES.format(root=cfg.library_root), file=sys.stderr)
        return 1
    if query.strip() and not cfg.index_path.is_file():
        print(ERR_NO_INDEX, file=sys.stderr)
        return 1
    sys.stdout.write(pack_library(cfg, query, tokens))
    return 0


def _stats(cfg: Config) -> int:
    if not _require_index(cfg):
        return 1
    conn = connect(cfg.index_path)
    init_schema(conn)
    files = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
    chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    try:
        vectors = conn.execute("SELECT COUNT(*) FROM chunk_vec_map").fetchone()[0]
    except Exception:
        vectors = 0
    conn.close()
    sys.stdout.write(
        stats_text(files, chunks, vectors, str(cfg.library_root), str(cfg.index_path))
    )
    return 0


def _read(cfg: Config, rel: str, chars: int) -> int:
    try:
        sys.stdout.write(read_file(cfg, rel, chars))
        return 0
    except OutsideLibrary as e:
        print(ERR_OUTSIDE.format(path=e.path), file=sys.stderr)
        return 1
    except FileNotFoundError:
        print(ERR_NOT_FOUND.format(path=rel), file=sys.stderr)
        return 1


def _list(cfg: Config, cmd: str, query: str, limit: int, chars: int, as_json: bool) -> int:
    indexed = cmd in {"search", "precise", "fts", "vec"}
    if indexed:
        if not query_tokens(query):
            print(ERR_EMPTY_QUERY, file=sys.stderr)
            return 1
    elif cmd in {"grep", "path", "tags"} and not query.strip():
        print(ERR_EMPTY_QUERY, file=sys.stderr)
        return 1
    if indexed and not _require_index(cfg):
        return 1
    conn = None
    root = cfg.library_root
    try:
        if indexed:
            conn = connect(cfg.index_path)
            init_schema(conn)
        if cmd == "search":
            rows = hybrid_search(conn, query, max(limit, 32), chars)
        elif cmd == "precise":
            rows = precise_search(conn, query, max(limit, 32), chars)
        elif cmd == "fts":
            rows = fts_search(conn, query, limit, chars)
        elif cmd == "vec":
            rows = vec_search(conn, query, limit, chars)
        elif cmd == "grep":
            rows = grep_search(root, query, limit, chars)
        elif cmd == "path":
            rows = path_search(root, query, limit)
        elif cmd == "tags":
            rows = tags_search(root, query, limit, chars)
        else:
            print(ERR_UNKNOWN, file=sys.stderr)
            return 1
    except InvalidRegex:
        print(ERR_BAD_REGEX, file=sys.stderr)
        return 1
    finally:
        if conn is not None:
            conn.close()
    if cmd in {"search", "precise"}:
        page = build_serp(root, query, rows, display=limit)
        if as_json:
            sys.stdout.write(serp_json(page))
            return 0
        digits = 4 if cmd == "precise" else 2
        sys.stdout.write(serp_text(page, digits=digits))
        return 0
    if as_json:
        sys.stdout.write(
            json.dumps([{"score": s, "path": p, "snippet": sn} for s, p, sn in rows])
            + "\n"
        )
        return 0
    sys.stdout.write(hits_text(rows))
    return 0
