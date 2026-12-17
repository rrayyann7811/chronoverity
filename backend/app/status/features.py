"""Pre-decision text shared by generation and future inference (§10.2)."""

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


def build_classifier_input(
    question: str,
    scope: TemporalScope,
    evidence: list[Evidence],
    set_aside: list[Evidence],
    conflicts: list[Conflict],
) -> str:
    """§10.2. Never expose model scores, conflict flags or decisions."""
    temporal = [
        e
        for e in set_aside
        if e.set_aside_reason in {"expired", "future", "superseded"}
    ]
    items = evidence[:4] + temporal[:2]
    headers = [
        f"[{i}] state={e.set_aside_reason or e.validity_state} source={e.source_type} A={e.authority:.2f} valid={e.valid_from or 'unknown'}..{e.valid_to or 'open'} |"
        for i, e in enumerate(items, 1)
    ]
    scope_text = f"{scope.kind} range={scope.start or 'open'}..{scope.end or 'open'} reference={scope.reference_date}"
    passages = [passage(e) for e in items]

    def render() -> str:
        lines = [f"{question} | {scope_text}"]
        for header, (answer, context) in zip(headers, passages, strict=True):
            lines.append(" ".join([header, *answer, *context]))
        return "\n".join(lines)

    text = render()
    while len(text.split()) >= 380 or token_count(text) > 512:
        context = max((p[1] for p in passages), key=len, default=[])
        if context:
            del context[-5:]
        else:
            answer = max((p[0] for p in passages), key=len, default=[])
            if answer:
                del answer[-max(1, len(answer) // 5) :]
            elif question:
                question = question[:-10]
            else:
                raise ValueError("Metadata alone exceeds classifier budget")
        text = render()
    return text
