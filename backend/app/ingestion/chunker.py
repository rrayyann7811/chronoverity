"""Paragraph-aware chunks with sentence overlap (AGENTS.md §6.1)."""

import re

from app.db.models import Chunk
from app.ingestion.loader import DocumentMeta
from app.text import split_sentences


def chunk_document(meta: DocumentMeta, content: str) -> list[Chunk]:
    # Slice the source by offsets instead of reconstructing Markdown from words.
    units: list[tuple[int, int]] = []
    breaks = set()
    cursor = 0
    for sentence in split_sentences(content):
        left = content.index(sentence, cursor)
        if "\n" in content[cursor:left]:
            breaks.add(len(units))
        cursor = left + len(sentence)
        words = list(re.finditer(r"\S+", sentence))
        width = 70 if len(words) > 100 else len(words)
        for i in range(0, len(words), width):
            part = words[i : i + width]
            units.append((left + part[0].start(), left + part[-1].end()))
    chunks = []
    start = 0
    sizes = [len(content[a:b].split()) for a, b in units]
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
        text = content[units[start][0] : units[end - 1][1]]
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
