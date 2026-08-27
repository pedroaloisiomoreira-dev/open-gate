from __future__ import annotations

import sys

from opengate.chunk import chunk_markdown
from opengate.config import Config
from opengate.db import connect, init_schema
from opengate.embed import embed_blobs


def index_library(cfg: Config, force: bool = False) -> tuple[int, int, int]:
    root = cfg.library_root
    md_files = sorted(p for p in root.rglob("*.md") if p.is_file())
    conn = connect(cfg.index_path)
    init_schema(conn)

    indexed = skipped = removed = 0
    seen: set[str] = set()
    pending: list[tuple[str, float, int, list[tuple[str, str]]]] = []
    for path in md_files:
        rel = path.relative_to(root).as_posix()
        seen.add(rel)
        st = path.stat()
        row = conn.execute(
            "SELECT mtime, size FROM files WHERE path = ?", (rel,)
        ).fetchone()
        if not force and row and row["mtime"] == st.st_mtime and row["size"] == st.st_size:
            skipped += 1
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"opengate: skip {rel}: {e}", file=sys.stderr)
            continue
        pending.append((rel, st.st_mtime, st.st_size, chunk_markdown(text)))

    bodies = [body for *_, parts in pending for _, body in parts]
    vectors = embed_blobs(bodies, "document") if bodies else []
    vi = 0
    for rel, mtime, size, parts in pending:
        _delete_path(conn, rel)
        for i, (heading, body) in enumerate(parts):
            blob = vectors[vi]
            vi += 1
            cur = conn.execute(
                "INSERT INTO chunks(path, chunk_index, heading, content) VALUES (?,?,?,?)",
                (rel, i, heading, body),
            )
            chunk_id = int(cur.lastrowid)
            conn.execute(
                "INSERT INTO chunk_vec(rowid, embedding) VALUES (?, ?)",
                (chunk_id, blob),
            )
            conn.execute(
                "INSERT INTO chunk_vec_map(vec_rowid, chunk_id) VALUES (?, ?)",
                (chunk_id, chunk_id),
            )
        conn.execute(
            "INSERT INTO files(path, mtime, size) VALUES (?, ?, ?)",
            (rel, mtime, size),
        )
        indexed += 1

    stale = [
        r["path"]
        for r in conn.execute("SELECT path FROM files").fetchall()
        if r["path"] not in seen
    ]
    for rel in stale:
        _delete_path(conn, rel)
        removed += 1

    conn.commit()
    conn.close()
    return indexed, skipped, removed


def _delete_path(conn, rel: str) -> None:
    ids = [int(r["id"]) for r in conn.execute("SELECT id FROM chunks WHERE path = ?", (rel,))]
    if ids:
        q = ",".join("?" * len(ids))
        conn.execute(f"DELETE FROM chunk_vec WHERE rowid IN ({q})", ids)
        conn.execute(f"DELETE FROM chunk_vec_map WHERE chunk_id IN ({q})", ids)
    conn.execute("DELETE FROM chunks WHERE path = ?", (rel,))
    conn.execute("DELETE FROM files WHERE path = ?", (rel,))
