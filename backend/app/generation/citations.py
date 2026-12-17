"""Numeric citation validation (§8.7), without entailment checks."""

import re

from app.text import split_sentences

_GROUP = re.compile(r"\[\s*(\d+(?:\s*,\s*\d+)*)\s*\]")


def parse_citations(text: str, count: int) -> list[int]:
    """Return valid IDs in order of first use."""
    return list(
        dict.fromkeys(
            n
            for group in _GROUP.findall(text)
            for value in group.split(",")
            if 1 <= (n := int(value)) <= count
        )
    )


def validate_citations(text: str, count: int) -> str:
    def replace(match: re.Match[str]) -> str:
        ids = parse_citations(match[0], count)
        return "[" + ", ".join(map(str, ids)) + "]" if ids else ""

    clean = _GROUP.sub(replace, text)
    return re.sub(r"[ \t]+([.,!?])", r"\1", clean).strip()


def cited_sentences(text: str, count: int) -> list[str]:
    """Attach trailing citations to their claim before splitting sentences."""
    clean = validate_citations(text, count)
    clean = re.sub(
        r"([.!])\s*((?:\[[\d, ]+\][ \t]*)+)",
        lambda m: " " + m[2].strip() + m[1] + " ",
        clean,
    )
    return split_sentences(clean)


def uncited_sentences(text: str, count: int) -> list[str]:
    return [
        s
        for s in cited_sentences(text, count)
        if not s.startswith("#")
        and not s.endswith("?")
        and re.search(r"\w", s)
        and not parse_citations(s, count)
    ]
