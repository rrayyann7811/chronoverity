"""Sentence boundaries and clean model inputs for notices and claims."""

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.db.models import Chunk

_BOUNDARY = re.compile(r"(?<=[.!?])[ \t]+")
_ABBR = re.compile(r"(?:\b(?:rs|no|dr|e\.g)|^\s*\d+)\.$", re.IGNORECASE)
_HEADER = re.compile(
    r"^(?:issued by\b|issuer\s*:|date(?: of publication)?\s*[:\d]|"
    r"reference\s*:?\s*KIT/|Kestrelwood Institute of Technology$|.*?, Kestrelwood Institute of Technology$)",
    re.IGNORECASE,
)
_MARKER = re.compile(r"^(?:\d+[.)]|\([a-z0-9]+\)|[-*•])(?:\s+|$)", re.IGNORECASE)


def model_text(chunk: "Chunk", *, body_only: bool = False) -> str:
    """§3. Preserve standalone titles for context and strip notice boilerplate."""
    lines = []
    for raw in chunk.text.splitlines():
        line = raw.strip()
        if not line or _HEADER.match(line):
            continue
        if body_only and line.startswith("#"):
            continue
        line = re.sub(r"^#{1,6}\s+", "", line)
        if clean := _MARKER.sub("", line):
            lines.append(clean)
    return "\n".join(lines)


def split_sentences(text: str) -> list[str]:
    """Keep headings and list lines separate, preserving decimals and abbreviations."""
    result = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("#"):
            result.append(line)
            continue
        start = 0
        for match in _BOUNDARY.finditer(line):
            part = line[start : match.start()].strip()
            if _ABBR.search(part):
                continue
            if (
                re.search(r"\b[ap]\.m\.$", part, re.IGNORECASE)
                and line[match.end() :][:1].islower()
            ):
                continue
            if part:
                result.append(part)
            start = match.end()
        if tail := line[start:].strip():
            result.append(tail)
    return result
