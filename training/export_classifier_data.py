"""Materialize classifier inputs, coverage and validation interventions (§10.1)."""

import json
import logging
import sqlite3
import zlib
from collections import Counter
from pathlib import Path
from random import Random
from typing import Any

from app.config import ROOT
from app.schemas import AnswerStatus as S
from app.schemas import Conflict, Evidence, TemporalScope
from app.status.features import build_classifier_input, token_count
from app.status.rules import apply_status

from training.synth_corpora import ORGS, Question

Groups = dict[str, tuple[list[Question], dict[str, str]]]
OUT = ROOT / "data/synthetic_v2"
CORPORA = ROOT / "data/synthetic_corpora"
VAL = list(ORGS)[-1]
LOG = logging.getLogger(__name__)
Row = dict[str, Any]


def retrieved(q: Question, kept: list[Evidence], aside: list[Evidence]) -> bool:
    return set(q.gold) <= {e.doc_id for e in kept + aside}


def unpack(
    db: sqlite3.Connection, key: str
) -> tuple[TemporalScope, list[Evidence], list[Evidence], list[Conflict]]:
    data = db.execute("SELECT payload FROM pipeline WHERE key=?", (key,)).fetchone()[0]
    scope, e, a, c = json.loads(zlib.decompress(data))
    return (
        TemporalScope(**scope),
        [Evidence(**i) for i in e],
        [Evidence(**i) for i in a],
        [Conflict(**i) for i in c],
    )


def split_groups(questions: list[Question]) -> dict[str, str]:
    """§10.1. Reserve all Vayun groups, then sample 10% of the remaining groups."""
    pool = sorted({q.group for q in questions if q.org != VAL})
    test = set(Random(42).sample(pool, round(len(pool) * 0.1)))
    return {
        q.group: "val" if q.org == VAL else "test" if q.group in test else "train"
        for q in questions
    }


def write_jsonl(path: Path, rows: list[Row]) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    tmp.replace(path)


def describe(rows: list[Row]) -> dict[str, Any]:
    """§10.1. Measure label agreement rather than relabeling retrieval errors."""
    kept = [r for r in rows if r["kept"]]
    return {
        "designed": len(rows),
        "kept": len(kept),
        "dropped": len(rows) - len(kept),
        "rule_matches": sum(r["rule_status"] == r["label"] for r in kept),
        "agreement": sum(r["rule_status"] == r["label"] for r in kept) / len(kept)
        if kept
        else None,
        "agreement_all": sum(r["rule_status"] == r["label"] for r in rows) / len(rows)
        if rows
        else None,
    }


def probe_row(
    db: sqlite3.Connection, q: Question, key: str, original: str
) -> Row | None:
    """§10.1. Only retain interventions whose gold documents survived rescoring."""
    scope, e, a, c = unpack(db, key)
    if not retrieved(q, e, a):
        return None
    kind, label = {
        "dispute": ("identical_values", S.CURRENT),
        "equal": ("value_removed", S.INSUFFICIENT),
        "authority": ("low_authority", S.CURRENT),
    }[q.scenario]
    return {
        "id": q.id,
        "kind": kind,
        "original": original,
        "text": build_classifier_input(q.question, scope, e, a, c),
        "expected": label,
        "rule_status": apply_status(scope, e, a, c)[0].status,
    }


def write_data(
    db: sqlite3.Connection, groups: Groups, probe_keys: dict[str, dict[str, str]]
) -> None:
    split = split_groups([q for qs, _ in groups.values() for q in qs])
    rows: dict[str, list[Row]] = {"train": [], "test": [], "val": []}
    audit = []
    probes = []
    longest = 0
    for org, (questions, keys) in groups.items():
        LOG.info("Formatting %s", org)
        for q in questions:
            scope, e, a, c = unpack(db, keys[q.id])
            rule = apply_status(scope, e, a, c)[0].status
            kept = retrieved(q, e, a)
            record = {
                "id": q.id,
                "org": q.org,
                "group": q.group,
                "scenario": q.scenario,
                "label": q.label,
                "rule_status": rule,
            }
            audit.append(
                {
                    **record,
                    "kept": kept,
                    "question": q.question,
                    "as_of": q.as_of,
                    "gold": q.gold,
                }
            )
            if not kept:
                continue
            text = build_classifier_input(q.question, scope, e, a, c)
            longest = max(longest, token_count(text))
            rows[split[q.group]].append({**record, "text": text})
            if org == VAL and q.scenario in {"dispute", "equal", "authority"}:
                key = probe_keys.get(q.scenario, keys)[q.id]
                if probe := probe_row(db, q, key, text):
                    probes.append(probe)
    rng = Random(42)
    for name, records in rows.items():
        rng.shuffle(records)
        write_jsonl(OUT / f"{name}.jsonl", records)
    write_jsonl(OUT / "audit.jsonl", audit)
    write_jsonl(OUT / "probes.jsonl", probes)
    stats = {
        "seed": 42,
        "max_tokens": longest,
        "by_label": {
            s.value: describe([r for r in audit if r["label"] == s]) for s in S
        },
        "organisations": {
            org: {
                "documents": len(list((CORPORA / org).glob("*.md"))),
                "questions": len(qs),
            }
            for org, (qs, _) in groups.items()
        },
        "splits": {
            name: {
                "rows": len(rs),
                "groups": len({r["group"] for r in rs}),
                "classes": Counter(r["label"] for r in rs),
            }
            for name, rs in rows.items()
        },
        "probes": Counter(p["kind"] for p in probes),
    }
    (OUT / "stats.json").write_text(json.dumps(stats, indent=2, sort_keys=True) + "\n")
    LOG.info("Exported %s", stats)
