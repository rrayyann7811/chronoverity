import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import pytest
from training.export_classifier_data import VAL, retrieved, split_groups
from training.synth_corpora import ORGS, Question, corpus
from training.tune_hybrid import tune

from app.ingestion.loader import load_corpus
from app.schemas import AnswerStatus as S
from app.status import features
from app.status.rules import apply_status
from app.temporal.scope import parse_scope
from tests.test_status import NOW, PAIR, source


@pytest.mark.parametrize("org", ORGS)
def test_corpora(org: str, tmp_path: Path) -> None:
    questions = corpus(tmp_path, org)
    docs = {m.doc_id: (m, b) for m, b in load_corpus(tmp_path)}
    assert 25 <= len(docs) <= 35
    for m, b in docs.values():
        assert 150 <= len(b.split()) <= 400
        assert (
            f"Issued by {m.issuer}" in b
            and f"Date of publication {m.published_date}" in b
        )
        assert "₹" in b and len(re.findall(r"^\d+\. ", b, re.MULTILINE)) >= 6
        if m.supersedes:
            assert (m.valid_from - docs[m.supersedes][0].valid_to).days == 1
    assert Counter(q.label for q in questions) == {s: 216 for s in S}
    assert len(questions) == len({q.question for q in questions})
    designs = defaultdict(list)
    for q in questions:
        designs[q.scenario, q.group].append(q)
        assert set(q.gold) <= docs.keys()
    assert all(10 <= len(rows) <= 15 for rows in designs.values())
    assert {q.scenario for q in questions} == {
        "version",
        "range",
        "past",
        "expired",
        "temporary",
        "equal",
        "dispute",
        "authority",
        "missing",
        "absent",
    }
    for (kind, _), rows in designs.items():
        q = rows[0]
        ref = date.fromisoformat(q.as_of)
        if kind == "absent":
            assert not q.gold and all(
                q.group.split("/")[1] not in b for _, b in docs.values()
            )
            continue
        m, b = docs[q.gold[0]]
        if kind == "range":
            scope = parse_scope(q.question, ref)
            assert scope.start < m.valid_to < docs[q.gold[1]][0].valid_from < scope.end
            assert q.label == S.PERIOD_SPECIFIC
        if kind == "missing":
            assert "duplicate receipt costs ₹" in b and q.label == S.INSUFFICIENT
        if kind == "expired":
            assert m.valid_to < ref and q.label == S.OUTDATED
        if kind == "temporary":
            assert m.valid_from <= ref <= m.valid_to and q.label == S.PERIOD_SPECIFIC
        if kind in {"dispute", "equal", "authority"}:
            other, body = docs[q.gold[1]]
            assert other.issuer != m.issuer
            if kind == "authority":
                assert (
                    other.source_type in {"news", "blog", "forum"}
                    and q.label == S.CURRENT
                )
            else:
                assert other.source_type == m.source_type
                if kind == "equal":
                    formats = r"₹1,500|Rs\. 1500|1500 rupees"
                    assert (
                        len(set(re.findall(formats, b + body))) >= 2
                        and q.label == S.CURRENT
                    )
                else:
                    assert q.label == S.CONTESTED


def test_splits(tmp_path: Path) -> None:
    questions = [q for org in ORGS for q in corpus(tmp_path / org, org)]
    split = split_groups(questions)
    assert split == split_groups(list(reversed(questions)))
    assert all((split[q.group] == "val") == (q.org == VAL) for q in questions)
    train = [group for group, part in split.items() if part != "val"]
    assert list(split.values()).count("test") == round(0.1 * len(train))
    assert len(questions) == 5184


def test_gold() -> None:
    q = Question("id", "a", "g", "?", "2026-12-15", S.CONTESTED, ("1", "2"), "dispute")
    assert retrieved(q, [source()], [source(2, expired=2023)])
    assert not retrieved(q, [source(), source()], [])
    assert not retrieved(q, [], [])


def test_buckets_and_conflict_metadata(monkeypatch: pytest.MonkeyPatch) -> None:
    assert [features.bucket(x) for x in (0, 0.03, 0.1, 0.4, 0.8, 1)] == [
        "very low",
        "low",
        "mid",
        "high",
        "very high",
        "very high",
    ]
    with pytest.raises(ValueError):
        features.bucket(1.1)
    monkeypatch.setattr(features, "token_count", lambda t: 2 * len(t.split()) + 2)
    e = [source(i, r=0.4321, e=0.9876) for i in range(1, 7)]
    a = [source(i, expired=2020) for i in range(7, 10)]
    for item in e + a:
        item.snippet += " Additional context." * 70
    resolved = PAIR.model_copy(
        update={
            "chunk_a": "3",
            "chunk_b": "4",
            "resolved": True,
            "resolution": "authority",
            "contradiction_prob": 0.81,
        }
    )
    text = features.build_classifier_input("Fee?", NOW, e, a, [PAIR, resolved])
    assert text.count(" rel=") == text.count(" ans=") == text.count(" valid=") == 6
    assert text.count("conflict=unresolved p=0.9") == 2
    assert text.count("conflict=resolved by authority p=0.8") == 2
    assert "rel=high ans=very high" in text and "0.4321" not in text
    assert not any(s.value in text for s in S)
    assert len(text.split()) < 380 and features.token_count(text) <= 512


def test_tie_prefers_rules() -> None:
    rule = apply_status(NOW, [source()], [], [])[0]
    assert "Selected rules" in tune(
        ["CURRENT"], [rule], [(S.CURRENT, {"CURRENT": 1.0})]
    )


def test_interventions(tmp_path: Path) -> None:
    base = tmp_path / "base"
    rows = corpus(base, VAL)
    for scenario, edit in [("dispute", "equal"), ("equal", "removed:standard fee")]:
        changed = tmp_path / edit
        assert corpus(changed, VAL, probe=edit) == rows
        ids = {doc for q in rows if q.scenario == scenario for doc in q.gold}
        actual = {
            p.stem
            for p in base.glob("*.md")
            if p.read_bytes() != (changed / p.name).read_bytes()
        }
        assert actual and actual <= ids
        for q in rows:
            if q.scenario != scenario:
                continue
            clauses = []
            for doc in q.gold:
                body = (
                    (changed / f"{doc}.md")
                    .read_text()
                    .split("## Filing instructions")[0]
                )
                amounts = re.findall(
                    r"(?:₹|Rs\. )([0-9,]+)|([0-9]+) (?:rupees|hours|days)", body
                )
                clauses.append(
                    sorted(int((a or b).replace(",", "")) for a, b in amounts)
                )
            assert clauses[0] == clauses[1]
            assert len(clauses[0]) == (6 if scenario == "dispute" else 5)


def test_disagreements_are_audited() -> None:
    from training.export_classifier_data import describe

    rows = [
        {"label": "CURRENT", "rule_status": "CURRENT", "kept": True},
        {"label": "CURRENT", "rule_status": "INSUFFICIENT", "kept": True},
        {"label": "CURRENT", "rule_status": "UNSUPPORTED", "kept": False},
    ]
    stats = describe(rows)
    assert stats["agreement"] == 0.5 and stats["agreement_all"] == pytest.approx(1 / 3)
    assert stats["dropped"] == 1


def test_improvement_gate() -> None:
    from app.schemas import StatusDecision

    for size, mode in [(10, "hybrid"), (100, "rules")]:
        expected = [s.value for s in S for _ in range(size)]
        preds = [(S(label), {label: 1.0}) for label in expected]
        rules = [
            StatusDecision(
                status=label,
                rule_status=label,
                confidence=1.0,
                source="rules",
                reasons=[],
            )
            for label in expected
        ]
        rules[0].status = S.OUTDATED
        if size == 10:
            rules[1].status = S.OUTDATED
        assert f"Selected {mode}" in tune(expected, rules, preds)


def test_resume_with_fake_pipeline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import sqlite3
    from contextlib import closing
    from unittest.mock import Mock

    from training import build_classifier_data as builder

    qs = corpus(tmp_path, "tulsi")[:2]

    def rebuild(cfg: object, embedder: object) -> dict[str, int]:
        assert cfg.corpus_path == tmp_path
        assert cfg.database_path.parent == cfg.index_path
        assert cfg.index_path != builder.get_settings().index_path
        return {"documents": 32}

    monkeypatch.setattr(builder, "resolve_device", lambda _: "mps")
    monkeypatch.setattr(builder, "_load", Mock())
    monkeypatch.setattr(builder, "get_embedder", Mock())
    monkeypatch.setattr(builder, "rebuild", rebuild)
    infer = Mock(return_value=b"cached")
    monkeypatch.setattr(builder, "infer", infer)
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE pipeline(key TEXT PRIMARY KEY,payload BLOB NOT NULL)")
        first = builder.run_index(db, tmp_path, qs[:1], "demo")
        second = builder.run_index(db, tmp_path, qs, "demo")
        assert first[qs[0].id] == second[qs[0].id]
        assert infer.call_count == 2
        assert builder.run_index(db, tmp_path, qs, "demo") == second
        assert infer.call_count == 2
