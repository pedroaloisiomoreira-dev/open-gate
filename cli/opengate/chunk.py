from __future__ import annotations

import re

HEADING = re.compile(r"^(#{1,6})\s+(.*)$", re.M)
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200


def chunk_markdown(text: str) -> list[tuple[str, str]]:
    matches = list(HEADING.finditer(text))
    parts: list[tuple[str, str]] = []
    if not matches:
        return _split_long("", text.strip())
    if matches[0].start() > 0:
        pre = text[: matches[0].start()].strip()
        if pre:
            parts.extend(_split_long("", pre))
    for i, match in enumerate(matches):
        heading = match.group(2).strip()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip() or heading
        parts.extend(_split_long(heading, body))
    return parts or [("", text.strip())]


def _split_long(heading: str, content: str) -> list[tuple[str, str]]:
    if len(content) <= CHUNK_SIZE:
        return [(heading, content)]
    out: list[tuple[str, str]] = []
    i = 0
    while i < len(content):
        out.append((heading, content[i : i + CHUNK_SIZE]))
        if i + CHUNK_SIZE >= len(content):
            break
        i += CHUNK_SIZE - CHUNK_OVERLAP
    return out
