import re
from pathlib import Path

from app.ingestion.loader import load_corpus

DATA = Path(__file__).resolve().parents[2] / "data"


def test_corpus() -> None:
    docs = load_corpus(DATA / "corpus")
    ids = {m.doc_id for m, _ in docs}
    assert 26 <= len(docs) == len(ids) <= 30
    topics = {m.topic for m, _ in docs}
    assert {
        "attendance",
        "grading",
        "hostel-fee",
        "library-hours",
        "reevaluation-fee",
        "late-registration-waiver",
        "merit-scholarship",
        "online-exams",
        "dress-code",
        "canteen",
        "wifi",
        "bus-routes",
        "sports",
        "clubs",
        "anti-ragging",
        "id-cards",
    } <= topics
    assert sum(m.valid_from is None for m, _ in docs) == 2
    assert sorted(m.issuer for m, _ in docs if m.topic == "reevaluation-fee") == [
        "Examination Cell",
        "Finance Office",
    ]
    for m, body in docs:
        assert not m.supersedes or m.supersedes in ids
        assert not m.valid_from or not m.valid_to or m.valid_from <= m.valid_to
        assert 150 <= len(body.split()) <= 400
        assert not re.search(
            r"\b(?:placements?|salar(?:y|ies)|packages?)\b", body, re.IGNORECASE
        )
        if m.topic == "merit-scholarship":
            assert not re.search(
                r"CGPA[^.\n]*\d|\d+(?:\.\d+)?\s*CGPA", body, re.IGNORECASE
            )
