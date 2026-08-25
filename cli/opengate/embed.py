from __future__ import annotations

import array
import hashlib
import math
import os
import re
import sys
from typing import Literal

Kind = Literal["document", "query"]
MODEL = "nomic-ai/nomic-embed-text-v1.5"
DIM = 768
_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)

_model = None


def embed_texts(texts: list[str], kind: Kind) -> list[list[float]]:
    blobs = embed_blobs(texts, kind)
    out: list[list[float]] = []
    for blob in blobs:
        out.append(list(array.array("f", blob)))
    return out


def embed_blobs(texts: list[str], kind: Kind) -> list[bytes]:
    if not texts:
        return []
    if os.environ.get("OPEN_GATE_EMBED") == "hash":
        return [_hash_blob(t, kind) for t in texts]
    prefix = "search_query: " if kind == "query" else "search_document: "
    prefixed = [prefix + t.replace("\n", " ")[:8000] for t in texts]
    model = _embed_model()
    return [_float32_blob(v) for v in model.embed(prefixed)]


def _onnx_providers() -> list[str] | None:
    if sys.platform == "darwin":
        return ["CoreMLExecutionProvider", "CPUExecutionProvider"]
    return None


def _embed_model():
    global _model
    if _model is not None:
        return _model
    from fastembed import TextEmbedding

    threads = os.cpu_count() or 4
    providers = _onnx_providers()
    try:
        _model = TextEmbedding(model_name=MODEL, threads=threads, providers=providers)
    except Exception:
        _model = TextEmbedding(model_name=MODEL, threads=threads)
    return _model


def _float32_blob(vec) -> bytes:
    try:
        import numpy as np

        return np.ascontiguousarray(vec, dtype="<f4").tobytes()
    except Exception:
        return array.array("f", (float(x) for x in vec)).tobytes()


def _hash_blob(text: str, kind: Kind) -> bytes:
    return array.array("f", _hash_vec(text, kind)).tobytes()


def _hash_vec(text: str, kind: Kind) -> list[float]:
    prefix = "search_query: " if kind == "query" else "search_document: "
    vec = [0.0] * DIM
    for tok in _TOKEN_RE.findall((prefix + text).lower()):
        h = int(hashlib.blake2s(tok.encode(), digest_size=8).hexdigest(), 16)
        vec[h % DIM] += 1.0
        vec[(h // DIM) % DIM] += 0.5
    n = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / n for x in vec]
