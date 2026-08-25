from __future__ import annotations

from opengate.config import Config
from opengate.db import connect
from opengate.search import hybrid_search

CHARS_PER_TOKEN = 4


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return (len(text) + CHARS_PER_TOKEN - 1) // CHARS_PER_TOKEN


def _header(used: int, budget: int, files_n: int, truncated: int) -> str:
    return f"# opengate pack tokens={used}/{budget} files={files_n} truncated={truncated}\n"


def ranked_paths(cfg: Config, query: str) -> list[str]:
    root = cfg.library_root
    all_paths = [
        p.relative_to(root).as_posix()
        for p in sorted(root.rglob("*.md"))
        if p.is_file()
    ]
    if not query.strip():
        return all_paths
    if not cfg.index_path.is_file():
        raise FileNotFoundError(str(cfg.index_path))
    conn = connect(cfg.index_path)
    hits = hybrid_search(conn, query, limit=max(80, len(all_paths)), chars=40)
    conn.close()
    ordered: list[str] = []
    seen: set[str] = set()
    for _, path, _ in hits:
        if path not in seen:
            seen.add(path)
            ordered.append(path)
    for path in all_paths:
        if path not in seen:
            ordered.append(path)
    return ordered


def pack_library(cfg: Config, query: str = "", tokens: int = 256000) -> str:
    budget = max(8, tokens)
    files_n = 0
    truncated = 0
    body = ""
    for rel in ranked_paths(cfg, query):
        path = cfg.library_root / rel
        if not path.is_file():
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        piece = f"## {rel}\n{raw.rstrip()}\n\n"
        trial = body + piece
        hdr = _header(0, budget, files_n + 1, truncated)
        if estimate_tokens(hdr + trial) <= budget:
            body = trial
            files_n += 1
            continue
        remain_tok = budget - estimate_tokens(_header(0, budget, files_n + 1, 1) + body)
        remain_chars = remain_tok * CHARS_PER_TOKEN
        if remain_chars < 24:
            truncated = 1
            break
        cut = f"## {rel}\n{raw[: max(0, remain_chars - 20)].rstrip()}\n… truncated\n"
        if estimate_tokens(_header(0, budget, files_n + 1, 1) + body + cut) <= budget:
            body += cut
            files_n += 1
        truncated = 1
        break

    header = _header(0, budget, files_n, truncated)
    used = estimate_tokens(header + body)
    header = _header(used, budget, files_n, truncated)
    out = header + body
    while estimate_tokens(out) > budget and body:
        body = body[: max(0, len(body) - CHARS_PER_TOKEN)]
        truncated = 1
        header = _header(estimate_tokens(header + body), budget, files_n, truncated)
        out = header + body
    header = _header(estimate_tokens(header + body), budget, files_n, truncated)
    return header + body
