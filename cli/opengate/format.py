from __future__ import annotations

import json

from opengate.serp import Serp

ERR_UNKNOWN = "opengate: unknown command. try: opengate --help"
ERR_NO_INDEX = "opengate: index missing. run: opengate index"
ERR_NO_FILES = "opengate: 0 files in {root}. add .md then run: opengate index"
ERR_OUTSIDE = "opengate: path outside library: {path}"
ERR_NOT_FOUND = "opengate: not found: {path}"
ERR_EMPTY_QUERY = "opengate: empty query"
ERR_BAD_REGEX = "opengate: invalid regex"


def hits_text(rows: list[tuple[float, str, str]], digits: int = 2) -> str:
    if not rows:
        return "0 hits\n"
    lines: list[str] = []
    prec = max(2, int(digits))
    for i, (score, path, snippet) in enumerate(rows, 1):
        one = " ".join(snippet.split())
        lines.append(f"{i}\t{score:.{prec}f}\t{path}")
        lines.append(f"  {one}")
    return "\n".join(lines) + "\n"


def wrap_lines(text: str, width: int = 200, max_lines: int = 6) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur: list[str] = []
    for word in words:
        trial = " ".join(cur + [word]) if cur else word
        if len(trial) <= width:
            cur.append(word)
            continue
        if cur:
            lines.append(" ".join(cur))
            if len(lines) >= max_lines:
                return lines
        cur = [word] if len(word) <= width else [word[:width]]
    if cur and len(lines) < max_lines:
        lines.append(" ".join(cur))
    return lines[:max_lines]


def serp_text(page: Serp, digits: int = 2) -> str:
    lines: list[str] = []
    if page.answer:
        text, path = page.answer
        lines.append(f"answer\t{path}")
        for part in wrap_lines(text, 200, 6):
            lines.append(f"  {part}")
    hits = hits_text(page.hits, digits=digits).rstrip("\n")
    lines.append(hits)
    if page.related:
        lines.append("related\t" + "\t".join(page.related))
    return "\n".join(lines) + "\n"


def serp_json(page: Serp) -> str:
    answer = None
    if page.answer:
        answer = {"text": page.answer[0], "path": page.answer[1]}
    return (
        json.dumps(
            {
                "answer": answer,
                "hits": [
                    {"score": s, "path": p, "snippet": sn} for s, p, sn in page.hits
                ],
                "related": page.related,
            }
        )
        + "\n"
    )


def index_text(indexed: int, skipped: int, removed: int) -> str:
    return f"indexed\t{indexed}\tskipped\t{skipped}\tremoved\t{removed}\n"


def stats_text(files: int, chunks: int, vectors: int, library: str, index: str) -> str:
    return (
        f"files\t{files}\n"
        f"chunks\t{chunks}\n"
        f"vectors\t{vectors}\n"
        f"library\t{library}\n"
        f"index\t{index}\n"
    )
