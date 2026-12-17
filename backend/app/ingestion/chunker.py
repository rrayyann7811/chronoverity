"""Paragraph-aware chunks with sentence overlap (AGENTS.md §6.1)."""

import re

from app.db.models import Chunk
from app.ingestion.loader import DocumentMeta
from app.text import split_sentences


def chunk_document(meta: DocumentMeta, content: str) -> list[Chunk]:
    paragraphs = re.split(r"\n\s*\n|\n(?=#)", content.strip())
    units = []
    breaks = set()
    for paragraph in paragraphs:
        for sentence in split_sentences(paragraph):
            words = sentence.split()
            # Bound even unpunctuated passages, leaving room for overlap.
            if len(words) > 100:
                units.extend(
                    " ".join(words[i : i + 70]) for i in range(0, len(words), 70)
                )
            else:
                units.append(sentence)
        breaks.add(len(units))
    chunks = []
    start = 0
    sizes = [len(unit.split()) for unit in units]
    while start < len(units):
        end = start
        count = 0
        choices = []
        while end < len(units) and count + sizes[end] <= 220:
            count += sizes[end]
            end += 1
            if count >= 120 and end - start > 1:
                choices.append((end, count))
        if end < len(units) and choices:
            # Prefer complete paragraphs and avoid a short final fragment.
            remaining = sum(sizes[start:])
            end, _ = min(
                choices,
                key=lambda pair: (
                    remaining - pair[1] + sizes[pair[0] - 1] < 120,
                    pair[0] not in breaks,
                    abs(pair[1] - 170),
                ),
            )
        n = len(chunks) + 1
        text = " ".join(units[start:end])
        chunks.append(
            Chunk(
                chunk_id=f"{meta.doc_id}#{n}",
                doc_id=meta.doc_id,
                n=n,
                text=text,
                embed_text=f"{meta.title}. {text}",
                word_count=len(text.split()),
            )
        )
        if end == len(units):
            break
        start = end - 1
    return chunks
