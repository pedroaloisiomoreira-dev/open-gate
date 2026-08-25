from __future__ import annotations

import math
import os
import re
import sys
from collections import Counter

_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)
MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"
_RERANK_CHARS = 1500
_model = None


def rerank_backend() -> str:
    mode = (os.environ.get("OPEN_GATE_RERANK") or "").strip().lower()
    if mode == "hash" or os.environ.get("OPEN_GATE_EMBED") == "hash":
        return "hash"
    return "onnx"


def rerank_texts(query: str, documents: list[str]) -> list[float]:
    if not documents:
        return []
    if len(documents) == 1:
        return [1.0]
    docs = [d[:_RERANK_CHARS] for d in documents]
    q = (query or "")[:_RERANK_CHARS]
    if rerank_backend() == "hash":
        return _hash_rerank(q, docs)
    return _onnx_rerank(q, docs)


def _hash_rerank(query: str, documents: list[str]) -> list[float]:
    q_toks = [t.lower() for t in _TOKEN_RE.findall(query or "")]
    q_set = set(q_toks)
    nq = max(1, len(q_set))
    out: list[float] = []
    for doc in documents:
        d_toks = [t.lower() for t in _TOKEN_RE.findall(doc or "")]
        dc = Counter(d_toks)
        covered = sum(1 for t in q_set if dc[t])
        tf = sum(dc[t] for t in q_set)
        union = len(q_set | set(d_toks)) or 1
        jaccard = covered / union
        coverage = covered / nq
        tf_part = math.log1p(tf) / math.log1p(max(8, nq * 8))
        out.append(0.55 * coverage + 0.25 * jaccard + 0.20 * min(1.0, tf_part))
    return out


def _onnx_providers() -> list[str] | None:
    if sys.platform == "darwin":
        return ["CoreMLExecutionProvider", "CPUExecutionProvider"]
    return None


def _onnx_rerank(query: str, documents: list[str]) -> list[float]:
    global _model
    if _model is None:
        from fastembed.rerank.cross_encoder import TextCrossEncoder

        threads = os.cpu_count() or 4
        providers = _onnx_providers()
        try:
            _model = TextCrossEncoder(
                model_name=MODEL, threads=threads, providers=providers
            )
        except Exception:
            _model = TextCrossEncoder(model_name=MODEL, threads=threads)
    raw = list(_model.rerank(query, documents))
    return [_sigmoid(s) for s in raw]


def _sigmoid(x: float) -> float:
    z = max(-30.0, min(30.0, float(x)))
    return 1.0 / (1.0 + math.exp(-z))
