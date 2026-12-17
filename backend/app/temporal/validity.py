"""Inclusive temporal partition (§8.2)."""

from datetime import date

from app.db.models import Document
from app.retrieval.candidate import Candidate
from app.schemas import TemporalScope


def bounds(scope: TemporalScope) -> tuple[date, date]:
    if scope.kind == "explicit_range":
        return scope.start or date.min, scope.end or date.max
    return scope.reference_date, scope.reference_date


def gap_days(doc: Document, scope: TemporalScope) -> int:
    """Signed interval gap in §8.2. Negative means expired, positive means future."""
    start, end = bounds(scope)
    if doc.valid_from is None:
        return 0
    if doc.valid_to and doc.valid_to < start:
        return (doc.valid_to - start).days
    return max(0, (doc.valid_from - end).days)


def partition(
    candidates: list[Candidate], scope: TemporalScope
) -> tuple[list[Candidate], list[Candidate]]:
    start, end = bounds(scope)
    replaced = set()
    for item in candidates:
        doc = item.document
        gap = gap_days(doc, scope)
        item.set_aside_reason = None
        if doc.valid_from is None:
            item.validity_state = "unknown"
        elif gap < 0:
            item.validity_state = item.set_aside_reason = "expired"
        elif gap > 0:
            item.validity_state = item.set_aside_reason = "future"
        else:
            item.validity_state = "valid"
            if (
                doc.supersedes
                and doc.valid_from <= start
                and (doc.valid_to or date.max) >= end
            ):
                replaced.add(doc.supersedes)
    kept, aside = [], []
    for item in candidates:
        if item.set_aside_reason is None and item.document.doc_id in replaced:
            item.set_aside_reason = "superseded"
        (aside if item.set_aside_reason else kept).append(item)
    return kept, aside
