import json
from collections import Counter
from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.ingestion.loader import load_corpus
from app.schemas import AnswerStatus
from tests.test_corpus import DATA


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=500)
    as_of: date


class Handwritten(Question):
    id: str
    expected_status: AnswerStatus
    expected_answer_contains: list[str]
    notes: str


class Validation(Question):
    id: str
    gold_doc_ids: list[str]
    unsupported: bool = False
    insufficient: bool = False


class Example(Question):
    as_of: date | None
    status: AnswerStatus


def test_eval_files() -> None:
    directory = DATA / "eval"
    docs = {m.doc_id: m for m, _ in load_corpus(DATA / "corpus")}
    test = [
        Handwritten.model_validate_json(line)
        for line in (directory / "handwritten.jsonl").read_text().splitlines()
    ]
    val = [
        Validation.model_validate_json(line)
        for line in (directory / "retrieval_val.jsonl").read_text().splitlines()
    ]
    examples = [
        Example.model_validate(row)
        for row in json.loads((directory / "examples.json").read_text())
    ]
    assert len({q.id for q in test}) == len(test) >= 48
    assert len({q.id for q in val}) == len(val) >= 32
    assert len({q.question.casefold() for q in test + val}) == len(test) + len(val)
    counts = Counter(row.expected_status for row in test)
    assert all(counts[status] >= 8 for status in AnswerStatus)
    assert Counter(row.status for row in examples) == {
        status: 2 for status in AnswerStatus
    }
    for row in test:
        if row.expected_status == AnswerStatus.CONTESTED:
            assert set(row.expected_answer_contains) == {"₹500", "₹750"}
    assert sum(q.unsupported for q in val) >= 12
    assert sum(q.insufficient for q in val) >= 8
    assert sum(not (q.unsupported or q.insufficient) for q in val) >= 32
    for query in val:
        assert query.unsupported == (not query.gold_doc_ids)
        assert not (query.insufficient and query.unsupported)
        for key in query.gold_doc_ids:
            meta = docs[key]
            assert (
                (meta.valid_from or date.min)
                <= query.as_of
                <= (meta.valid_to or date.max)
            )


def test_similarity_controls() -> None:
    class Probe(Question):
        id: str

    rows = [
        Probe.model_validate_json(line)
        for line in (DATA / "eval/similarity_val.jsonl").read_text().splitlines()
    ]
    assert len({row.id for row in rows}) == len(rows) == 8
    assert len({row.question for row in rows}) == len(rows)
