import pytest

from app.ingestion.indexer import tokenize
from app.text import split_sentences


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("", []),
        ("  One sentence  ", ["One sentence"]),
        ("Go. Stop!", ["Go.", "Stop!"]),
        ("Ready? Yes.", ["Ready?", "Yes."]),
        ("Pay Rs. 500. Keep proof.", ["Pay Rs. 500.", "Keep proof."]),
        ("See No. 12.", ["See No. 12."]),
        ("Dr. Rao signed.", ["Dr. Rao signed."]),
        ("At 8 a.m. daily.", ["At 8 a.m. daily."]),
        ("By 7 p.m. Leave now.", ["By 7 p.m.", "Leave now."]),
        ("Bring ID, e.g. a card.", ["Bring ID, e.g. a card."]),
        ("CGPA 8.5. Apply.", ["CGPA 8.5.", "Apply."]),
        ("Pay ₹1,200.50. Done.", ["Pay ₹1,200.50.", "Done."]),
        ("1. Apply.\n2. Pay.", ["1. Apply.", "2. Pay."]),
        ("- Item one\n- Item two", ["- Item one", "- Item two"]),
        ("1) Take form\n2) Return form", ["1) Take form", "2) Return form"]),
    ],
)
def test_sentences(source: str, expected: list[str]) -> None:
    assert split_sentences(source) == expected


def test_tokens() -> None:
    assert tokenize("Fee: ₹1,200.50; 80% (8.5) Wi-Fi!") == [
        "fee",
        "₹1,200.50",
        "80",
        "8.5",
        "wi",
        "fi",
    ]
