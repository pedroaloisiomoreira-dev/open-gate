from __future__ import annotations

import hashlib
import math
import os
import re
from typing import Literal

Kind = Literal["document", "query"]
MODEL = "nomic-ai/nomic-embed-text-v1.5"
DIM = 768

_model = None


def embed_texts(texts: list[str], kind: Kind) -> list[list[float]]:
    if os.environ.get("OPEN_GATE_EMBED") == "hash":
        return [_hash_vec(t, kind) for t in texts]
    prefix = "search_query: " if kind == "query" else "search_document: "
    prefixed = [prefix + t.replace("\n", " ")[:8000] for t in texts]
    if not prefixed:
        return []
    global _model
    if _model is None:
        from fastembed import TextEmbedding

        _model = TextEmbedding(model_name=MODEL)
    return [list(map(float, v)) for v in _model.embed(prefixed)]


def _hash_vec(text: str, kind: Kind) -> list[float]:
    prefix = "search_query: " if kind == "query" else "search_document: "
    vec = [0.0] * DIM
    for tok in re.findall(r"[a-z0-9]+", (prefix + text).lower()):
        h = int(hashlib.sha256(tok.encode()).hexdigest(), 16)
        vec[h % DIM] += 1.0
        vec[(h // DIM) % DIM] += 0.5
    n = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / n for x in vec]
