"""Extractive answerability and character-aligned evidence (§8.4)."""

from dataclasses import dataclass
from functools import lru_cache
from math import exp
from typing import Protocol

from app.config import get_settings
from app.device import resolve_device
from app.text import split_sentences


@dataclass(frozen=True)
class Answer:
    E: float
    answer_span: str | None = None
    answer_sentence: str | None = None


class QA(Protocol):
    def answer(self, question: str, texts: list[str]) -> list[Answer]: ...


def containing_sentence(text: str, start: int, end: int) -> str:
    """Locate by offsets, including repeated spans and spans crossing a boundary."""
    # M1 chunks flatten paragraph breaks. A numbered Markdown section must
    # not inherit the preceding title and publication metadata.
    marker = text.rfind("## ", 0, start)
    cursor = marker + 3 if marker >= 0 else 0
    first = None
    for sentence in split_sentences(text[cursor:]):
        left = text.index(sentence, cursor)
        cursor = left + len(sentence)
        if left <= start < cursor:
            first = left
        if first is not None and cursor >= end:
            return text[first:cursor].strip()
    return text[start:end]


def decode_window(
    text: str,
    starts: list[float],
    ends: list[float],
    offsets: list[tuple[int, int] | None],
    cls: int,
) -> Answer:
    """§8.4. E = sigmoid(best context start + end − CLS start − CLS end)."""
    context = [i for i, pair in enumerate(offsets) if pair and pair[1] > pair[0]]
    first = sorted(context, key=starts.__getitem__, reverse=True)[:20]
    last = sorted(context, key=ends.__getitem__, reverse=True)[:20]
    best = max(
        ((starts[i] + ends[j], i, j) for i in first for j in last if i <= j < i + 30),
        default=None,
    )
    if best is None:
        return Answer(0)
    score, i, j = best
    margin = score - starts[cls] - ends[cls]
    probability = (
        1 / (1 + exp(-margin)) if margin >= 0 else exp(margin) / (1 + exp(margin))
    )
    a, b = offsets[i], offsets[j]
    assert a and b
    start, end = a[0], b[1]
    return Answer(
        probability, text[start:end].strip(), containing_sentence(text, start, end)
    )


class ExtractiveQA:
    def __init__(self, name: str, device: str) -> None:
        from transformers import AutoModelForQuestionAnswering, AutoTokenizer

        self.tokenizer = AutoTokenizer.from_pretrained(name, use_fast=True)
        self.model = (
            AutoModelForQuestionAnswering.from_pretrained(name)
            .to(resolve_device(device))
            .eval()
        )

    def answer(self, question: str, texts: list[str]) -> list[Answer]:
        """§8.4. Keep the highest E across overlapping windows for each chunk."""
        import torch

        if not texts:
            return []
        # Reserve at least 129 context tokens for the stride on unusually long queries.
        ids = self.tokenizer.encode(question, add_special_tokens=False)
        if len(ids) > 240:
            question = self.tokenizer.decode(ids[:240])
        batch = self.tokenizer(
            [question] * len(texts),
            texts,
            max_length=384,
            stride=128,
            truncation="only_second",
            padding=True,
            return_overflowing_tokens=True,
            return_offsets_mapping=True,
            return_tensors="pt",
        )
        mapping = batch.pop("overflow_to_sample_mapping").tolist()
        offsets = batch.pop("offset_mapping").tolist()
        answers = [Answer(0) for _ in texts]
        with torch.inference_mode():
            for base in range(0, len(mapping), 4):
                inputs = {
                    k: v[base : base + 4].to(self.model.device)
                    for k, v in batch.items()
                }
                output = self.model(**inputs)
                for w, (start, end) in enumerate(
                    zip(
                        output.start_logits.tolist(),
                        output.end_logits.tolist(),
                        strict=True,
                    ),
                    base,
                ):
                    idx = mapping[w]
                    context = [
                        tuple(pair) if seq == 1 else None
                        for pair, seq in zip(
                            offsets[w], batch.sequence_ids(w), strict=True
                        )
                    ]
                    cls = (
                        batch["input_ids"][w]
                        .tolist()
                        .index(self.tokenizer.cls_token_id)
                    )
                    answer = decode_window(texts[idx], start, end, context, cls)
                    if answer.E > answers[idx].E:
                        answers[idx] = answer
        return answers


@lru_cache
def get_qa() -> QA:
    settings = get_settings()
    return ExtractiveQA(settings.QA_MODEL, settings.DEVICE)
