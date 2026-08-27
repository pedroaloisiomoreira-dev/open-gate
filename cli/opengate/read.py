from __future__ import annotations

from pathlib import Path

from opengate.config import Config


class OutsideLibrary(Exception):
    def __init__(self, path: str) -> None:
        super().__init__(path)
        self.path = path


def resolve_in_library(root: Path, rel: str) -> Path:
    root = root.resolve()
    given = Path(rel)
    if given.is_absolute():
        raise OutsideLibrary(rel)
    candidate = (root / rel).resolve()
    if not candidate.is_relative_to(root):
        raise OutsideLibrary(rel)
    return candidate


def read_file(cfg: Config, relpath: str, chars: int) -> str:
    path = resolve_in_library(cfg.library_root, relpath)
    if not path.is_file():
        raise FileNotFoundError(relpath)
    text = path.read_text(encoding="utf-8", errors="replace")
    if len(text) <= chars:
        return text if text.endswith("\n") else text + "\n"
    return text[:chars] + "\n… truncated\n"
