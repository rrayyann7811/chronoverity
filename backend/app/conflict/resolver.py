"""Resolve conflicting document positions (§8.5)."""

from typing import Literal

from app.retrieval.candidate import Candidate

Resolution = Literal["supersedes", "authority", "same_issuer_recency"]


def resolve(
    a: Candidate, b: Candidate, margin: float
) -> tuple[Resolution | None, Candidate | None]:
    """§8.5. Apply explicit replacement, authority margin, then within-issuer recency."""
    x, y = a.document, b.document
    if x.supersedes == y.doc_id:
        return "supersedes", a
    if y.supersedes == x.doc_id:
        return "supersedes", b
    if a.A != b.A and abs(a.A - b.A) + 1e-12 >= margin:
        return "authority", a if a.A > b.A else b
    if x.issuer == y.issuer and x.published_date != y.published_date:
        return "same_issuer_recency", a if x.published_date > y.published_date else b
    return None, None
