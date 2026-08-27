import os
import subprocess
import sys
from pathlib import Path

LIB = Path("library")


def _og(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "opengate", *args],
        capture_output=True,
        text=True,
        check=False,
        env=os.environ.copy(),
    )


def test_library_corpus_has_tagged_notes():
    notes = [p for p in LIB.rglob("*.md") if p.name != "README.md"]
    assert len(notes) >= 50
    folders = {p.parent.relative_to(LIB).as_posix() for p in notes}
    for want in ("produto", "retrieval", "cursor", "notas", "receitas", "stack"):
        assert want in folders, want
    for path in notes:
        text = path.read_text(encoding="utf-8")
        assert text.startswith("---\n"), path
        fm = text.split("---", 2)[1]
        assert "tags:" in fm, path


def test_shipped_library_answers_what_is_open_gate(tmp_path, monkeypatch):
    index = tmp_path / "index.db"
    cfg = tmp_path / "config.json"
    cfg.write_text("{}")
    monkeypatch.setenv("OPEN_GATE_CONFIG", str(cfg))
    monkeypatch.setenv("OPEN_GATE_LIBRARY_ROOT", str(LIB.resolve()))
    monkeypatch.setenv("OPEN_GATE_INDEX_PATH", str(index))
    monkeypatch.setenv("OPEN_GATE_EMBED", "hash")
    monkeypatch.setenv("OPEN_GATE_RERANK", "hash")
    idx = _og("index")
    assert idx.returncode == 0, idx.stderr
    p = _og("search", "o que é open gate")
    assert p.returncode == 0, p.stderr
    lines = p.stdout.splitlines()
    assert lines[0].startswith("answer\t"), p.stdout
    assert "produto/o-que-e.md" in lines[0]
    body = " ".join(ln.strip() for ln in lines[1:] if ln.startswith("  "))
    assert "CLI" in body or "plugin" in body
    fts = _og("search", "o que é FTS5")
    assert fts.returncode == 0, fts.stderr
    assert fts.stdout.splitlines()[0].startswith("answer\t")
    assert "retrieval/fts5.md" in fts.stdout.splitlines()[0]
    tags = _og("tags", "receitas", "--limit", "20")
    assert tags.returncode == 0, tags.stderr
    assert "zero-hits.md" in tags.stdout
