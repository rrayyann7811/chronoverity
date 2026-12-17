"""Shared sentence boundaries for notices and claims."""

import re

_BOUNDARY = re.compile(r"(?<=[.!?])\s+|\n+(?=\s*(?:[-*•]|\d+[.)])\s)")
_ABBR = re.compile(r"(?:\b(?:rs|no|dr|e\.g)|^\s*\d+)\.$", re.IGNORECASE)


def split_sentences(text: str) -> list[str]:
    """Keep decimal points, honorifics, time expressions and list markers intact."""
    result = []
    start = 0
    for match in _BOUNDARY.finditer(text):
        part = text[start : match.start()].strip()
        if _ABBR.search(part):
            continue
        if (
            re.search(r"\b[ap]\.m\.$", part, re.IGNORECASE)
            and text[match.end() :][:1].islower()
        ):
            continue
        if part:
            result.append(part)
        start = match.end()
    if tail := text[start:].strip():
        result.append(tail)
    return result
