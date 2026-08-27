from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from opengate.search import _STOP, _frontmatter_tags, content_tokens, query_tokens

_Q_START = re.compile(
    r"(?ix)^\s*("
    r"o\s+que(\s+[eé])?|"
    r"que\s+[eé]|"
    r"qual(\s+[eé])?|quais|"
    r"como|quando|onde|quem|"
    r"porqu[eê]|porque|por\s+que|"
    r"what|when|where|who|why|how|which|"
    r"define|defin[ií](?:ção|cao)?|explica(?:r)?|explain"
    r")\b"
)
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")
_HEADING = re.compile(r"^(#{1,6})\s+(.*)$", re.M)
_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)


@dataclass(frozen=True)
class Serp:
    answer: tuple[str, str] | None
    hits: list[tuple[float, str, str]]
    related: list[str]


def looks_like_question(query: str) -> bool:
    text = (query or "").strip()
    if not text:
        return False
    if text.endswith("?") or text.endswith("？"):
        return True
    return bool(_Q_START.search(text))


def build_serp(
    root: Path, query: str, hits: list[tuple[float, str, str]], display: int | None = None
) -> Serp:
    shown = hits if display is None else hits[: max(0, int(display))]
    return Serp(
        answer=extract_answer(root, query, hits),
        hits=shown,
        related=related_terms(root, query, [p for _, p, _ in shown]),
    )


def extract_answer(
    root: Path, query: str, hits: list[tuple[float, str, str]]
) -> tuple[str, str] | None:
    if not looks_like_question(query) or not hits:
        return None
    want = content_tokens(query)
    if not want:
        return None
    best: tuple[int, str, str] | None = None
    for _, path, _ in hits:
        text = _read_note(root, path)
        if not text:
            continue
        scored = _best_span(text, want)
        if scored is None:
            continue
        score, span = scored
        if best is None or score > best[0]:
            best = (score, span, path)
    if best is None:
        return None
    return (best[1], best[2])


def related_terms(
    root: Path, query: str, hit_paths: list[str], limit: int = 8
) -> list[str]:
    if not hit_paths:
        return []
    q_set = {t.lower() for t in query_tokens(query)}
    tags: list[str] = []
    headings: list[str] = []
    distinctive: list[str] = []
    seen: set[str] = set()

    def add(bucket: list[str], item: str) -> None:
        key = item.lower()
        if key in seen or key in q_set:
            return
        seen.add(key)
        bucket.append(item)

    for rel in hit_paths[:5]:
        text = _read_note(root, rel)
        if not text:
            continue
        for tag in _frontmatter_tags(text):
            add(tags, f"tag:{tag}")
        for heading in _headings(text)[:4]:
            add(headings, heading)
        for tok in _distinctive_tokens(text, q_set)[:6]:
            add(distinctive, tok)

    siblings = _sibling_paths(root, hit_paths, tags, distinctive, seen)
    ordered = siblings + tags + headings + distinctive
    return ordered[:limit]


def _read_note(root: Path, rel: str) -> str:
    path = root / rel
    if not path.is_file():
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _strip_frontmatter(text: str) -> str:
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    if end < 0:
        return text
    return text[end + 4 :].lstrip("\n")


def _sentences(text: str) -> list[str]:
    body = _strip_frontmatter(text)
    parts = _SENT_SPLIT.split(body)
    return [" ".join(p.split()) for p in parts if p.strip()]


def _best_span(text: str, want: list[str]) -> tuple[int, str] | None:
    best: tuple[int, str] | None = None
    for sent in _sentences(text):
        score = _span_score(sent, want)
        if score < 3:
            continue
        if best is None or score > best[0]:
            best = (score, sent)
    if best is None:
        return None
    return (best[0], best[1][:800])


def _span_score(sentence: str, want: list[str]) -> int:
    low = sentence.lower()
    words = _TOKEN_RE.findall(low)
    found = sum(1 for t in want if t in words or t in low)
    if found < len(want):
        return 0
    score = 2
    if _definitional(low, want):
        score += 3
    n = len(words)
    if n >= 8:
        score += 1
    if n < 5:
        score -= 2
    return score


def _definitional(low: str, want: list[str]) -> bool:
    for tok in want:
        pat = re.escape(tok)
        if re.search(rf"\b{pat}\b\s+(é|e|is|are|was|were|são|significa|means)\b", low):
            return True
        if re.search(rf"\b(é|são)\s+(um|uma)\b.*\b{pat}\b", low):
            return True
        if re.search(rf"\b(is|are|was|were)\s+(a|an)\b.*\b{pat}\b", low):
            return True
    return False


def _headings(text: str) -> list[str]:
    body = _strip_frontmatter(text)
    out: list[str] = []
    for match in _HEADING.finditer(body):
        title = " ".join(match.group(2).split())
        if 2 <= len(title) <= 48:
            out.append(title)
    return out


def _distinctive_tokens(text: str, q_set: set[str]) -> list[str]:
    body = _strip_frontmatter(text)
    if len(body) < 80:
        return []
    counts: dict[str, int] = {}
    for tok in _TOKEN_RE.findall(body):
        low = tok.lower()
        if low in _STOP or low in q_set or len(low) < 4:
            continue
        if low.isdigit():
            continue
        counts[low] = counts.get(low, 0) + 1
    return sorted(counts, key=lambda t: (-counts[t], -len(t), t))


def _sibling_paths(
    root: Path,
    hit_paths: list[str],
    tags: list[str],
    distinctive: list[str],
    seen: set[str],
) -> list[str]:
    hit_set = set(hit_paths)
    want_tags = {t[4:].lower() for t in tags if t.startswith("tag:")}
    needles = [t.lower() for t in distinctive[:6]]
    found: list[str] = []
    for path in sorted(p for p in root.rglob("*.md") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        if rel in hit_set or rel.lower() in seen:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        file_tags = {t.lower() for t in _frontmatter_tags(text)}
        low = text.lower()
        share_tag = bool(want_tags & file_tags)
        share_tok = any(n in low for n in needles)
        if not (share_tag or share_tok):
            continue
        seen.add(rel.lower())
        found.append(rel)
        if len(found) >= 3:
            break
    return found
