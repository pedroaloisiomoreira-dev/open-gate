from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

_PACKAGE_DIR = Path(__file__).resolve().parent
DEFAULT_LIBRARY = (_PACKAGE_DIR / ".." / ".." / "library").resolve()
DEFAULT_INDEX = Path.home() / ".config/open-gate/index.db"
DEFAULT_CONFIG = Path.home() / ".config/open-gate/config.json"


class ConfigError(Exception):
    pass


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ConfigError(f"opengate: invalid config JSON: {path}") from e
    if not isinstance(data, dict):
        raise ConfigError(f"opengate: invalid config JSON: {path}")
    return data


@dataclass(frozen=True)
class Config:
    library_root: Path
    index_path: Path
    embed_model: str
    embed_dim: int
    default_limit: int
    snippet_chars: int
    read_chars: int
    pack_tokens: int


def load_config() -> Config:
    data: dict = {}
    cfg_env = os.environ.get("OPEN_GATE_CONFIG")
    if cfg_env:
        cfg_path = Path(cfg_env)
        if cfg_path.is_file():
            data = _read_json(cfg_path)
    elif DEFAULT_CONFIG.is_file():
        data = _read_json(DEFAULT_CONFIG)

    env_lib = os.environ.get("OPEN_GATE_LIBRARY_ROOT")
    if env_lib:
        library = Path(env_lib)
    elif data.get("libraryRoot"):
        library = Path(data["libraryRoot"])
        if not library.expanduser().exists():
            library = DEFAULT_LIBRARY
    else:
        library = DEFAULT_LIBRARY
    index = Path(os.environ.get("OPEN_GATE_INDEX_PATH") or data.get("indexPath") or DEFAULT_INDEX)
    return Config(
        library_root=library.expanduser().resolve(),
        index_path=index.expanduser().resolve(),
        embed_model=str(data.get("embedModel") or "nomic-ai/nomic-embed-text-v1.5"),
        embed_dim=int(data.get("embedDim") or 768),
        default_limit=int(data.get("defaultLimit") or 5),
        snippet_chars=int(data.get("snippetChars") or 200),
        read_chars=int(data.get("readChars") or 4000),
        pack_tokens=int(data.get("packTokens") or 256000),
    )


def ensure_config_file(cfg: Config) -> None:
    if os.environ.get("OPEN_GATE_CONFIG"):
        return
    DEFAULT_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    if DEFAULT_CONFIG.exists():
        return
    DEFAULT_CONFIG.write_text(
        json.dumps(
            {
                "libraryRoot": str(cfg.library_root),
                "indexPath": str(cfg.index_path),
                "embedModel": cfg.embed_model,
                "embedDim": cfg.embed_dim,
                "defaultLimit": cfg.default_limit,
                "snippetChars": cfg.snippet_chars,
                "readChars": cfg.read_chars,
                "packTokens": cfg.pack_tokens,
            },
            indent=2,
        )
        + "\n"
    )
