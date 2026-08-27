from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def og_env(tmp_path, monkeypatch):
    library = tmp_path / "library"
    library.mkdir()
    for src in FIXTURES.glob("*.md"):
        shutil.copy(src, library / src.name)
    index = tmp_path / "index.db"
    cfg = tmp_path / "config.json"
    cfg.write_text(
        json.dumps(
            {
                "libraryRoot": str(library),
                "indexPath": str(index),
                "embedModel": "nomic-ai/nomic-embed-text-v1.5",
                "embedDim": 768,
                "defaultLimit": 5,
                "snippetChars": 200,
                "readChars": 4000,
            }
        )
    )
    monkeypatch.setenv("OPEN_GATE_CONFIG", str(cfg))
    monkeypatch.setenv("OPEN_GATE_LIBRARY_ROOT", str(library))
    monkeypatch.setenv("OPEN_GATE_INDEX_PATH", str(index))
    monkeypatch.setenv("OPEN_GATE_EMBED", "hash")
    monkeypatch.setenv("OPEN_GATE_RERANK", "hash")
    os.environ["OPEN_GATE_CONFIG"] = str(cfg)
    os.environ["OPEN_GATE_LIBRARY_ROOT"] = str(library)
    os.environ["OPEN_GATE_INDEX_PATH"] = str(index)
    os.environ["OPEN_GATE_EMBED"] = "hash"
    os.environ["OPEN_GATE_RERANK"] = "hash"
    return {"library": library, "index": index, "config": cfg}
