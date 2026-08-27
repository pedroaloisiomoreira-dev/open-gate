from __future__ import annotations

import fnmatch
import re
import sqlite3
from pathlib import Path

import yaml

from opengate.embed import embed_blobs
from opengate.rerank import rerank_texts

RRF_K = 60
_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)
_STOP = frozenset(
    {
        "o",
        "a",
        "os",
        "as",
        "um",
        "uma",
        "uns",
        "umas",
        "de",
        "da",
        "do",
        "das",
        "dos",
        "e",
        "é",
        "em",
        "no",
        "na",
        "que",
        "qual",
        "quais",
        "como",
        "quando",
        "onde",
        "quem",
        "porque",
        "porquê",
        "por",
        "pra",
        "para",
        "the",
        "an",
        "is",
        "are",
        "was",
        "were",
        "be",
        "what",
        "when",
        "where",
        "who",
        "why",
        "how",
        "which",
        "define",
        "explain",
        "explica",
        "and",
        "or",
        "to",
        "of",
        "in",
        "on",
        "at",
        "this",
        "that",
        "with",
        "from",
        "for",
        "not",
        "md",
    }
)


class InvalidRegex(ValueError):
    pass


def query_tokens(query: str) -> list[str]:
    return _TOKEN_RE.findall(query or "")


def content_tokens(query: str) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for tok in query_tokens(query):
        low = tok.lower()
        if low in _STOP or len(low) < 2:
            continue
        if low in seen:
            continue
        seen.add(low)
        out.append(low)
    return out


def _pool_size(limit: int) -> int:
    n = max(1, int(limit))
    return max(64, n * 8)


def _snippet(text: str, chars: int) -> str:
    return " ".join(text.split())[:chars]


def _snippet_around(text: str, tokens: list[str], chars: int) -> str:
    lower = text.lower()
    pos = -1
    span = 0
    for tok in tokens:
        needle = tok.lower()
        if not needle:
            continue
        found = lower.find(needle)
        if found >= 0:
            pos = found
            span = len(tok)
            break
    if pos < 0:
        return _snippet(text, chars)
    start = max(0, pos - 40)
    end = min(len(text), pos + span + 80)
    return _snippet(text[start:end], chars)


def _match_expr(tokens: list[str], op: str) -> str:
    parts: list[str] = []
    for tok in tokens:
        cleaned = tok.replace('"', "")
        if cleaned:
            parts.append(f'"{cleaned}"')
    if not parts:
        return ""
    return f" {op} ".join(parts)


def _best_by_path(
    rows: list[tuple[float, str, str, int]],
) -> list[tuple[float, str, str, int]]:
    seen: set[str] = set()
    out: list[tuple[float, str, str, int]] = []
    for item in rows:
        path = item[1]
        if path in seen:
            continue
        seen.add(path)
        out.append(item)
    return out


def _fts_match(conn, expr: str, limit: int):
    if not expr:
        return []
    try:
        return conn.execute(
            """
            SELECT chunks.id, chunks.path, chunks.content, bm25(chunks_fts) AS rank
            FROM chunks_fts
            JOIN chunks ON chunks.id = chunks_fts.rowid
            WHERE chunks_fts MATCH ?
            ORDER BY rank
            LIMIT ?
            """,
            (expr, limit),
        ).fetchall()
    except sqlite3.OperationalError:
        return []


def _fts_chunks(
    conn, query: str, pool: int, chars: int
) -> list[tuple[float, str, str, int]]:
    tokens = content_tokens(query)
    if not tokens:
        return []
    rows = _fts_match(conn, _match_expr(tokens, "AND"), pool)
    out: list[tuple[float, str, str, int]] = []
    for row in rows:
        bm = float(row["rank"])
        score = 1.0 / (1.0 + abs(bm))
        out.append(
            (
                score,
                row["path"],
                _snippet_around(row["content"], tokens, chars),
                int(row["id"]),
            )
        )
    return out


def fts_search_ids(
    conn, query: str, limit: int, chars: int
) -> list[tuple[float, str, str, int]]:
    return _best_by_path(_fts_chunks(conn, query, _pool_size(limit), chars))[:limit]


def fts_search(conn, query: str, limit: int, chars: int = 200) -> list[tuple[float, str, str]]:
    return [(s, p, sn) for s, p, sn, _ in fts_search_ids(conn, query, limit, chars)]


def _vec_chunks(
    conn, query: str, pool: int, chars: int
) -> list[tuple[float, str, str, int]]:
    tokens = query_tokens(query)
    vecs = embed_blobs([query], "query")
    if not vecs:
        return []
    rows = conn.execute(
        """
        SELECT chunks.id, chunks.path, chunks.content, knn.distance AS distance
        FROM (
            SELECT rowid, distance
            FROM chunk_vec
            WHERE embedding MATCH ?
            ORDER BY distance
            LIMIT ?
        ) AS knn
        JOIN chunks ON chunks.id = knn.rowid
        """,
        (vecs[0], pool),
    ).fetchall()
    out: list[tuple[float, str, str, int]] = []
    for row in rows:
        dist = float(row["distance"])
        score = 1.0 / (1.0 + dist)
        out.append(
            (
                score,
                row["path"],
                _snippet_around(row["content"], tokens, chars),
                int(row["id"]),
            )
        )
    return out


def vec_search_ids(
    conn, query: str, limit: int, chars: int
) -> list[tuple[float, str, str, int]]:
    return _best_by_path(_vec_chunks(conn, query, _pool_size(limit), chars))[:limit]


def vec_search(conn, query: str, limit: int, chars: int = 200) -> list[tuple[float, str, str]]:
    return [(s, p, sn) for s, p, sn, _ in vec_search_ids(conn, query, limit, chars)]


def _precise_pool(limit: int) -> int:
    n = max(1, int(limit))
    return max(128, n * 16)


def _chunk_ids_fts(conn, query: str, pool: int) -> list[int]:
    tokens = content_tokens(query)
    if not tokens:
        return []
    rows = _fts_match(conn, _match_expr(tokens, "AND"), pool)
    return [int(row["id"]) for row in rows]


def _chunks_by_ids(
    conn, ids: list[int], tokens: list[str], chars: int
) -> list[tuple[str, str, str, int]]:
    if not ids:
        return []
    by_id: dict[int, sqlite3.Row] = {}
    step = 400
    for i in range(0, len(ids), step):
        batch = ids[i : i + step]
        q = ",".join("?" * len(batch))
        for row in conn.execute(
            f"SELECT id, path, content FROM chunks WHERE id IN ({q})", batch
        ):
            by_id[int(row["id"])] = row
    out: list[tuple[str, str, str, int]] = []
    for chunk_id in ids:
        row = by_id.get(chunk_id)
        if not row:
            continue
        text = row["content"]
        out.append(
            (row["path"], text, _snippet_around(text, tokens, chars), int(row["id"]))
        )
    return out


def precise_search(
    conn, query: str, limit: int, chars: int = 200
) -> list[tuple[float, str, str]]:
    tokens = content_tokens(query)
    pool = _precise_pool(limit)
    ids = _chunk_ids_fts(conn, query, pool)
    cands = _chunks_by_ids(conn, ids, tokens, chars)
    if not cands:
        return []
    scores = rerank_texts(query, [text for _, text, _, _ in cands])
    ranked = sorted(zip(scores, cands), key=lambda item: -item[0])
    rows = [
        (score, path, snippet, chunk_id)
        for score, (path, _, snippet, chunk_id) in ranked
    ]
    return [(s, p, sn) for s, p, sn, _ in _best_by_path(rows)[:limit]]


def hybrid_search(
    conn, query: str, limit: int, chars: int = 200
) -> list[tuple[float, str, str]]:
    pool = _pool_size(limit)
    fts_paths = _best_by_path(_fts_chunks(conn, query, pool, chars))
    if not fts_paths:
        return []
    fts_set = {path for _, path, _, _ in fts_paths}
    vec_paths = _best_by_path(_vec_chunks(conn, query, pool, chars))
    scores: dict[str, float] = {}
    meta: dict[str, str] = {}
    for rank, (_, path, snippet, _) in enumerate(fts_paths, 1):
        scores[path] = 1.0 / (RRF_K + rank)
        meta[path] = snippet
    for rank, (_, path, _, _) in enumerate(vec_paths, 1):
        if path not in fts_set:
            continue
        scores[path] = scores.get(path, 0.0) + 1.0 / (RRF_K + rank)
    ranked = sorted(scores.items(), key=lambda x: -x[1])[:limit]
    return [(score, path, meta[path]) for path, score in ranked]


def grep_search(root: Path, regex: str, limit: int, chars: int) -> list[tuple[float, str, str]]:
    try:
        cre = re.compile(regex, re.IGNORECASE)
    except re.error as e:
        raise InvalidRegex(regex) from e
    hits: list[tuple[float, str, str]] = []
    for path in sorted(p for p in root.rglob("*.md") if p.is_file()):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        m = cre.search(text)
        if not m:
            continue
        rel = path.relative_to(root).as_posix()
        start = max(0, m.start() - 40)
        hits.append((1.0, rel, _snippet(text[start : m.end() + 80], chars)))
        if len(hits) >= limit:
            break
    return hits


def path_search(root: Path, glob: str, limit: int) -> list[tuple[float, str, str]]:
    hits: list[tuple[float, str, str]] = []
    for path in sorted(p for p in root.rglob("*.md") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        if fnmatch.fnmatch(rel, glob) or fnmatch.fnmatch(path.name, glob):
            hits.append((1.0, rel, rel))
        if len(hits) >= limit:
            break
    return hits


def tags_search(root: Path, tag: str, limit: int, chars: int) -> list[tuple[float, str, str]]:
    want = tag.lower()
    hits: list[tuple[float, str, str]] = []
    for path in sorted(p for p in root.rglob("*.md") if p.is_file()):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        tags = _frontmatter_tags(text)
        if want not in [t.lower() for t in tags]:
            continue
        rel = path.relative_to(root).as_posix()
        hits.append((1.0, rel, _snippet(text, chars)))
        if len(hits) >= limit:
            break
    return hits


def _frontmatter_tags(text: str) -> list[str]:
    if not text.startswith("---"):
        return []
    end = text.find("\n---", 3)
    if end < 0:
        return []
    try:
        data = yaml.safe_load(text[3:end])
    except Exception:
        return []
    if not isinstance(data, dict):
        return []
    tags = data.get("tags") or []
    if isinstance(tags, str):
        return [tags]
    return [str(t) for t in tags]
