"""Filter and compare extracted claims (§8.5)."""

import re
from datetime import date
from decimal import Decimal
from itertools import combinations

import numpy as np

from app.config import get_settings
from app.conflict.nli import NLI, get_nli
from app.conflict.resolver import resolve
from app.ingestion.indexer import Embedder, get_embedder
from app.retrieval.candidate import Candidate
from app.schemas import Conflict


def normalize_span(span: str) -> str:
    """§8.5. Canonicalize rupee amounts and numbers without collapsing distinct times."""
    text = span.casefold().strip()
    text = re.sub(r"(?:₹|\b(?:rs\.?|inr))\s*(?=\d)", "", text)
    text = re.sub(r"(?<=\d)(?:\s*rupees?\b|/-)", "", text)
    number = re.fullmatch(r"(\d[\d,]*(?:\.\d+)?)\s*%?\.?", text)
    if number:
        return str(Decimal(number[1].replace(",", "")).normalize())
    return " ".join(re.findall(r"[^\W_]+", text))


def overlaps(a: Candidate, b: Candidate) -> bool:
    """§8.5. Require a nonempty intersection of the two inclusive validity intervals."""
    x, y = a.document, b.document
    return max(x.valid_from or date.min, y.valid_from or date.min) <= min(
        x.valid_to or date.max, y.valid_to or date.max
    )


def sentence_cosines(pairs: list[tuple[str, str]], embedder: Embedder) -> list[float]:
    """§8.5. Cosine is the dot product of unit BGE sentence vectors."""
    if not pairs:
        return []
    texts = list(dict.fromkeys(s for pair in pairs for s in pair))
    vectors = np.asarray(embedder.encode(texts))
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    unit = dict(zip(texts, vectors / np.maximum(norms, 1e-12), strict=True))
    return [float(np.clip(unit[a] @ unit[b], -1, 1)) for a, b in pairs]


def eligible_pairs(
    items: list[Candidate], tau_rel: float | None = None, tau_ans: float | None = None
) -> list[tuple[Candidate, Candidate]]:
    """§8.5. Apply the ten-candidate cap before filtering on E and answer spans."""
    settings = get_settings()
    rel = settings.TAU_REL if tau_rel is None else tau_rel
    ans = settings.TAU_ANS if tau_ans is None else tau_ans
    top = sorted(
        (i for i in items if not i.set_aside_reason), key=lambda i: -i.preliminary
    )[:10]
    eligible = [
        i
        for i in top
        if i.E >= ans and i.R >= rel and i.answer_span and i.answer_sentence
    ]
    return [
        (a, b)
        for a, b in combinations(eligible, 2)
        if a.document.doc_id != b.document.doc_id
        and overlaps(a, b)
        and normalize_span(a.answer_span) != normalize_span(b.answer_span)
    ]


def contradictions(pairs: list[tuple[str, str]], nli: NLI) -> list[float]:
    """§8.5. Use the stronger direction for each pair in one batched request."""
    rows = nli.predict([pair for x, y in pairs for pair in ((x, y), (y, x))])
    return [
        max(a["contradiction"], b["contradiction"])
        for a, b in zip(rows[::2], rows[1::2], strict=True)
    ]


def detect(
    items: list[Candidate], threshold: float, margin: float, nli: NLI | None = None
) -> list[Conflict]:
    """§8.5. Mark resolved losers and assign maximum unresolved contradiction C."""
    for item in items:
        item.C = 0
    pairs = eligible_pairs(items)
    if not pairs:
        return []
    sentences = [(a.answer_sentence or "", b.answer_sentence or "") for a, b in pairs]
    sims = sentence_cosines(sentences, get_embedder())
    selected = [
        (pair, sent)
        for pair, sent, sim in zip(pairs, sentences, sims, strict=True)
        if sim >= get_settings().SIM_MIN
    ]
    if not selected:
        return []
    scores = contradictions([sent for _, sent in selected], nli or get_nli())
    conflicts = []
    for ((a, b), (x, y)), p in zip(selected, scores, strict=True):
        if p < threshold:
            continue
        rule, winner = resolve(a, b, margin)
        if winner:
            loser = b if winner is a else a
            loser.set_aside_reason = {
                "supersedes": "superseded",
                "authority": "overridden_by_authority",
                "same_issuer_recency": "overridden_by_recency",
            }[rule]
        else:
            a.C = max(a.C, p)
            b.C = max(b.C, p)
        conflicts.append(
            Conflict(
                chunk_a=a.chunk.chunk_id,
                chunk_b=b.chunk.chunk_id,
                sentence_a=x,
                sentence_b=y,
                contradiction_prob=p,
                resolved=winner is not None,
                resolution=rule,
                winner=winner.chunk.chunk_id if winner else None,
            )
        )
    return conflicts
