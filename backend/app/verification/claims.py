"""Split cited prose into factual and meta claims (§8.8)."""

import re
from dataclasses import dataclass
from typing import Literal

from app.generation.citations import (
    cited_sentences,
    parse_citations,
    validate_citations,
)

_META = re.compile(
    r"^(?:(?:the |this |these |our )?(?:available |provided |supplied |cited |selected |current )*"
    r"(?:documents?|sources?|evidence|passages?|records?|knowledge base|information|materials?) "
    r"(?:(?:do(?:es)? not|don['’]t|doesn['’]t|cannot|can['’]t) (?:specify|mention|state|provide|include|confirm|cover|list|give|establish|indicate|say|address|show|answer)|lack\w*|omit\w*|are insufficient|is insufficient|disagree|conflict)\b"
    r"|(?:this|it|that|the (?:answer|policy|rule|information)|this (?:policy|rule|information)) (?:may|might|could) (?:no longer|not|be outdated)\b"
    r"|(?:the )?requested (?:detail|information) is (?:missing|unavailable|not specified)"
    r"|(?:there is|there are) (?:no|insufficient|not enough) (?:evidence|information|documents?|sources?)"
    r"|(?:i|we) (?:cannot|can['’]t|do not have)\b"
    r"|.*?\b(?:is|are|was|were) not (?:specified|provided|stated|covered|given|listed|mentioned) (?:in|by) (?:the |these )?(?:provided |available )?(?:documents?|sources?|evidence|knowledge base)\b)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Sentence:
    text: str
    kind: Literal["factual", "meta"]
    citations: list[int]
    original: str


def split_claims(answer: str, count: int) -> list[Sentence]:
    result = []
    for sentence in cited_sentences(answer, count):
        text = validate_citations(sentence, 0)
        if re.search(r"\w", text):
            result.append(
                Sentence(
                    text,
                    "meta" if _META.search(text) else "factual",
                    parse_citations(sentence, count),
                    sentence,
                )
            )
    return result
