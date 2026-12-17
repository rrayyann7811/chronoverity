from pathlib import Path

import pytest

from app.db.models import Chunk
from app.features.answerability import containing_sentence
from app.ingestion.chunker import chunk_document
from app.ingestion.loader import load_document
from app.text import model_text, split_sentences


def test_model_text() -> None:
    text = """# Notice
Issued by Registrar
Date of publication 2023-06-10
## 1. Rates
1. Pay Rs. 500.
(a) Retain proof.
Reference KIT/2023/FEES"""
    assert model_text(Chunk(text=text)) == "Notice\nRates\nPay Rs. 500.\nRetain proof."
    assert split_sentences("## 1. Rules\n1.\nApply now.\n(a)\nKeep proof.") == [
        "## 1. Rules",
        "1.",
        "Apply now.",
        "(a)",
        "Keep proof.",
    ]


@pytest.mark.parametrize(
    ("key", "span", "sentence"),
    [
        (
            "library-handbook",
            "08:00",
            "The central library is open only from 08:00 to 22:00 daily.",
        ),
        ("library-blog", "24×7", "The central library is open 24×7."),
        ("reevaluation-exam", "₹500", "The re-evaluation fee is ₹500 per paper."),
        ("reevaluation-finance", "₹750", "The re-evaluation fee is ₹750 per paper."),
    ],
)
def test_real_sentence(key: str, span: str, sentence: str) -> None:
    meta, source = load_document(
        Path(__file__).resolve().parents[2] / "data/corpus" / f"{key}.md"
    )
    (chunk,) = chunk_document(meta, source)
    assert chunk.text == source
    clean = model_text(chunk)
    assert "##" not in clean and "Issued by" not in clean and "KIT/" not in clean
    start = clean.index(span)
    assert containing_sentence(clean, start, start + len(span)) == sentence


def test_span_cannot_cross_heading_boundary() -> None:
    from app.features.answerability import decode_window

    text = "Hours\nOpen daily."
    # The unconstrained best span would begin in the heading and end in the body.
    answer = decode_window(
        text, [0, 8, 7, 1], [0, 0, 0, 9], [None, (0, 5), (6, 10), (11, 16)], 0
    )
    assert answer.answer_span == "Open daily"
    assert answer.answer_sentence == "Open daily."
