from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

from opengate.banner import print_banner
from opengate.config import load_config
from opengate.format import hits_text, index_text, stats_text
from opengate.index import index_library
from opengate.pack import pack_library
from opengate.search import hybrid_search
from opengate.db import connect, init_schema


def demo_files() -> Path:
    return Path(__file__).resolve().parent / "samples"


def run_demo() -> int:
    src = demo_files()
    notes = sorted(src.glob("*.md"))
    if not notes:
        print("opengate: demo files missing", file=sys.stderr)
        return 1

    print_banner()
    print("demo — 3 notas temporárias, embeddings hash (sem nomic)\n")

    with tempfile.TemporaryDirectory(prefix="opengate-demo-") as tmp:
        tmp_p = Path(tmp)
        lib = tmp_p / "library"
        lib.mkdir()
        for note in notes:
            shutil.copy(note, lib / note.name)

        os.environ["OPEN_GATE_LIBRARY_ROOT"] = str(lib)
        os.environ["OPEN_GATE_INDEX_PATH"] = str(tmp_p / "index.db")
        os.environ["OPEN_GATE_CONFIG"] = str(tmp_p / "config.json")
        os.environ["OPEN_GATE_EMBED"] = "hash"
        os.environ["OPEN_GATE_RERANK"] = "hash"

        cfg = load_config()
        indexed, skipped, removed = index_library(cfg, force=True)
        sys.stdout.write("index\n")
        sys.stdout.write(index_text(indexed, skipped, removed))

        conn = connect(cfg.index_path)
        init_schema(conn)
        rows = hybrid_search(conn, "xylophone-unique-token-9241", limit=5, chars=80)
        files = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
        chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        try:
            vectors = conn.execute("SELECT COUNT(*) FROM chunk_vec_map").fetchone()[0]
        except Exception:
            vectors = 0
        conn.close()

        sys.stdout.write("\nsearch xylophone-unique-token-9241\n")
        sys.stdout.write(hits_text(rows))
        sys.stdout.write("\nstats\n")
        sys.stdout.write(
            stats_text(files, chunks, vectors, str(cfg.library_root), str(cfg.index_path))
        )
        sys.stdout.write("\npack\n")
        sys.stdout.write(pack_library(cfg, "xylophone-unique-token-9241", tokens=400))

    print("demo ok — a library real é library/ neste repo. depois: opengate index")
    return 0
