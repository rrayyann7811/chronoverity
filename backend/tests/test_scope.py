from datetime import date

import pytest

from app.temporal.scope import parse_scope

TODAY = date(2026, 12, 15)
OTHER = date(2020, 2, 2)


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("5 May 2021", "2021-05-05"),
        ("05/05/2021", "2021-05-05"),
        ("2021-05-05", "2021-05-05"),
        ("as of 5 May 2021", "2021-05-05"),
        ("on 06/05/2021", "2021-05-06"),
        ("by 2021-05-05", "2021-05-05"),
        ("as of 2021", "2021-12-31"),
        ("as of 2026", "2026-12-15"),
        ("as of 2029", "2029-12-31"),
    ],
)
def test_point(expression: str, expected: str) -> None:
    scope = parse_scope(f"What applied {expression}?", OTHER, TODAY)
    assert (
        scope.kind == "explicit_point"
        and scope.reference_date == date.fromisoformat(expected)
    )
    assert scope.matched_text == expression


@pytest.mark.parametrize(
    ("expression", "start", "end"),
    [
        ("March 2022", "2022-03-01", "2022-03-31"),
        ("February 2024", "2024-02-01", "2024-02-29"),
        ("in 2021", "2021-01-01", "2021-12-31"),
        ("the 2021 rule", "2021-01-01", "2021-12-31"),
        ("2023-24", "2023-07-01", "2024-06-30"),
        ("2023-2024", "2023-07-01", "2024-06-30"),
        ("AY 2023-24", "2023-07-01", "2024-06-30"),
        ("before 2021", None, "2020-12-31"),
        ("before 1 March 2024", None, "2024-02-29"),
        ("after 2021", "2021-01-01", "2026-12-15"),
        ("since 2022-01-03", "2022-01-03", "2026-12-15"),
        ("after 7 May 2021", "2021-05-07", "2026-12-15"),
        ("since 1990", "1990-01-01", "2026-12-15"),
        ("this year", "2026-01-01", "2026-12-31"),
        ("last year", "2025-01-01", "2025-12-31"),
        ("2100", "2100-01-01", "2100-12-31"),
    ],
)
def test_range(expression: str, start: str | None, end: str) -> None:
    scope = parse_scope(expression, OTHER, TODAY)
    assert scope.kind == "explicit_range" and scope.matched_text
    assert scope.start == (date.fromisoformat(start) if start else None)
    assert scope.end == date.fromisoformat(end)
    assert scope.reference_date == min(scope.end, TODAY)


@pytest.mark.parametrize(
    "question",
    [
        "May I apply?",
        "second paper",
        "₹500",
        "Rs. 2021",
        "₹2021",
        "80%",
        "2021%",
        "8:00",
        "10 p.m.",
        "CGPA 8.5",
        "room 2021",
        "block 4",
        "block 2021",
        "No. 2021",
        "#2021",
        "1989",
        "2101",
        "31/02/2021",
        "₹1,200.50",
        "Any fee?",
    ],
)
def test_no_date(question: str) -> None:
    scope = parse_scope(question, None, TODAY)
    assert (
        scope.kind == "implicit_now"
        and scope.reference_date == TODAY
        and scope.matched_text is None
    )


@pytest.mark.parametrize("term", ["now", "currently", "at present", "today"])
def test_clock(term: str) -> None:
    scope = parse_scope(f"Is this valid {term}?", OTHER, TODAY)
    assert (
        scope.kind == "implicit_now"
        and scope.reference_date == OTHER
        and scope.matched_text == term
    )


def test_identifier_before_scope() -> None:
    scope = parse_scope("What did room 2021 cost in 2023?", OTHER, TODAY)
    assert scope.start == date(2023, 1, 1)
    assert parse_scope("What did a room in 2021 cost?", OTHER, TODAY).start == date(
        2021, 1, 1
    )


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("What was the attendance rule in 2021?", "What was the attendance rule?"),
        ("How much for 2023-24?", "How much?"),
        ("In March 2022, what applied?", "what applied?"),
        ("Fees as of 2025?", "Fees?"),
        ("How much was it during AY 2023-24?", "How much was it?"),
        ("Do I pay ₹500 today?", "Do I pay ₹500?"),
        ("May I use room 2021?", "May I use room 2021?"),
    ],
)
def test_decompose(question: str, expected: str) -> None:
    from app.temporal.scope import content_query

    assert content_query(question, parse_scope(question, today=TODAY)) == expected
