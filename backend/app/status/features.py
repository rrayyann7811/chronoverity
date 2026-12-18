"""Pre-decision text shared by generation and future inference (§10.2)."""

from bisect import bisect_right
from functools import lru_cache
from typing import Protocol

from app.db.models import Chunk
from app.schemas import Conflict, Evidence, TemporalScope
from app.text import model_text, split_sentences


class Vocabulary(Protocol):
    def encode(self, text: str) -> list[int]: ...


@lru_cache
def vocabulary() -> Vocabulary:
    """Reuse the DeBERTa-v3 xsmall SentencePiece vocabulary without model weights."""
    from huggingface_hub import hf_hub_download
    from huggingface_hub.errors import LocalEntryNotFoundError
    from sentencepiece import SentencePieceProcessor

    try:
        path = hf_hub_download(
            "cross-encoder/nli-deberta-v3-xsmall", "spm.model", local_files_only=True
        )
    except LocalEntryNotFoundError:
        path = hf_hub_download("microsoft/deberta-v3-xsmall", "spm.model")
    return SentencePieceProcessor(model_file=path)


def token_count(text: str) -> int:
    """§10.2. Include CLS and SEP."""
    return len(vocabulary().encode(text)) + 2


def passage(item: Evidence) -> tuple[list[str], list[str]]:
    sentences = split_sentences(model_text(Chunk(text=item.snippet), body_only=True))
    if not sentences:
        return (item.answer_span or item.title).split(), []
    index = next(
        (
            i
            for i, s in enumerate(sentences)
            if item.answer_span and item.answer_span in s
        ),
        0,
    )
    answer = sentences.pop(index)
    return answer.split(), " ".join(sentences).split()[:40]


def bucket(value: float) -> str:
    """§10.2. Retain resolution near zero for the calibrated R and E distributions."""
    if not 0 <= value <= 1:
        raise ValueError("Expected a probability")
    return ("very low", "low", "mid", "high", "very high")[
        bisect_right((0.03, 0.10, 0.4, 0.8), value)
    ]


def signals(item: Evidence, conflicts: list[Conflict]) -> str:
    """§10.2. Prefer unresolved conflicts, then strongest contradiction. Floor to deciles."""
    text = f" rel={bucket(item.scores.R)} ans={bucket(item.scores.E)}"
    pairs = [c for c in conflicts if item.chunk_id in (c.chunk_a, c.chunk_b)]
    if pairs:
        c = max(pairs, key=lambda c: (not c.resolved, c.contradiction_prob))
        outcome = f"resolved by {c.resolution}" if c.resolved else "unresolved"
        text += f" conflict={outcome} p=0.{min(9, int(c.contradiction_prob * 10))}"
    return text


def build_classifier_input(
    question: str,
    scope: TemporalScope,
    evidence: list[Evidence],
    set_aside: list[Evidence],
    conflicts: list[Conflict],
    *,
    legacy: bool = False,
) -> str:
    """§10.2. Keep evidence metadata intact. Never expose the rule decision."""
    temporal = [
        e
        for e in set_aside
        if e.set_aside_reason in {"expired", "future", "superseded"}
    ]
    items = evidence[:4] + temporal[:2]
    headers = [
        f"[{i}] state={e.set_aside_reason or e.validity_state} source={e.source_type} A={e.authority:.2f} valid={e.valid_from or 'unknown'}..{e.valid_to or 'open'}{'' if legacy else signals(e, conflicts)} |"
        for i, e in enumerate(items, 1)
    ]
    scope_text = f"{scope.kind} range={scope.start or 'open'}..{scope.end or 'open'} reference={scope.reference_date}"
    passages = [passage(e) for e in items]

    def render(context_words: int) -> str:
        lines = [f"{question} | {scope_text}"]
        for header, (answer, context) in zip(headers, passages, strict=True):
            lines.append(" ".join([header, *answer, *context[:context_words]]))
        return "\n".join(lines)

    def fits(text: str) -> bool:
        return len(text.split()) < 380 and token_count(text) <= 512

    text = render(40)
    if legacy:
        # Reproduce v1's five-word trimming order for the comparison row.
        while not fits(text):
            context = max((p[1] for p in passages), key=len, default=[])
            if not context:
                break
            del context[-5:]
            text = render(40)
    if fits(text):
        return text
    text = render(0)
    while not fits(text):
        answer = max((p[0] for p in passages), key=len, default=[])
        if answer:
            del answer[-max(1, len(answer) // 5) :]
        elif question:
            question = question[:-10]
        else:
            raise ValueError("Metadata alone exceeds classifier budget")
        text = render(0)
    low, high = 0, 40
    while low + 1 < high:
        mid = (low + high) // 2
        candidate = render(mid)
        if fits(candidate):
            text, low = candidate, mid
        else:
            high = mid
    return text
