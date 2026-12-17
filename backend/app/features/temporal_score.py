"""Temporal feature for selected and set-aside chunks."""

from math import exp

from app.db.models import Document
from app.schemas import TemporalScope
from app.temporal.validity import gap_days


def temporal_score(doc: Document, scope: TemporalScope, tau_days: float = 365) -> float:
    """§8.2: T = exp(-gap_days / TAU_DAYS), with zero gap for valid intervals
    and |reference_date - published_date| in days for unknown validity.
    """
    gap = (
        abs((scope.reference_date - doc.published_date).days)
        if doc.valid_from is None
        else abs(gap_days(doc, scope))
    )
    return exp(-gap / tau_days)
