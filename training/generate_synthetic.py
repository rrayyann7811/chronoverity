"""Seeded fictional policy timelines, split before assembling examples (§10.1)."""

import json
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from random import Random

from app.config import ROOT
from app.features.authority import authority
from app.schemas import AnswerStatus as Status
from app.schemas import Conflict, Evidence, ScoreBreakdown, TemporalScope
from app.status.features import build_classifier_input, token_count

TOPICS = [
    ("Works", "annual leave allowance", "days"),
    ("Labs", "travel reimbursement cap", "money"),
    ("Studio", "monthly work-from-home allowance", "days"),
    ("City", "water tariff per kilolitre", "money"),
    ("Borough", "street permit fee", "money"),
    ("Town", "overnight parking charge", "money"),
    ("League", "squad size limit", "players"),
    ("Cup", "transfer window length", "days"),
    ("Residences", "monthly maintenance charge", "money"),
    ("Housing Society", "visitor parking limit", "hours"),
    ("Gym", "monthly membership price", "money"),
    ("Reading Guild Library", "borrowing limit", "books"),
    ("Athletic Club", "guest pass limit", "visits"),
    ("Archive Library", "loan period", "days"),
]
QUESTIONS = (
    "What is the {a} at {e}?",
    "Can you confirm the {a} for {e}?",
    "How high is the {a} at {e}?",
    "What figure applies to the {a} at {e}?",
    "For {e}, what is the {a}?",
    "What does {e} set as its {a}?",
    "Which figure represents the {a} for {e}?",
    "Tell me the {a} at {e}.",
    "I need the exact {a} for {e}.",
    "What is {e}'s {a} under the rules?",
    "What should I use for the {a} at {e}?",
    "At {e}, what is the published {a}?",
    "How much is the {a} for {e}?",
    "What does the policy say the {a} is at {e}?",
    "Could you look up the {a} for {e}?",
    "What value has {e} approved for the {a}?",
)
STYLES = (
    "{e} sets the {a} at {v}.",
    "The {a} at {e} is {v}.",
    "For {e}, the {a} comes to {v}.",
    "Under the {e} rules, the {a} is fixed at {v}.",
)
SOURCES = ("official_policy", "official_circular", "department_notice")
NAMES = ["Amber", "Birch", "Cobalt", "Drift", "Ember", "Flint", "Glade", "Hazel", "Indigo", "Jade", "Kite", "Larch", "Moss", "Nova", "Opal", "Pine", "Quartz", "Reed", "Slate", "Thorn", "Umber", "Vale", "Willow", "Yarrow", "Zephyr"]
ENDS = ["brook", "crest", "dale", "fall", "field", "ford", "gate", "glen", "grove", "haven", "hill", "lake", "marsh", "mere", "mill", "moor", "park", "peak", "pine", "point", "port", "ridge", "rock", "shore", "spring", "stone", "strand", "vale", "view", "wick", "wood", "yard", "edge", "heath", "mount", "bridge", "bay", "dune", "bank", "run"]


@dataclass(frozen=True)
class Group:
    entity: str
    topic: str
    unit: str
    year: int
    values: tuple[int, ...]
    source: str

    @property
    def key(self) -> str:
        return f"{self.entity}/{self.topic}"


@dataclass
class Example:
    group: Group
    label: Status
    question: str
    scope: TemporalScope
    kept: list[Evidence]
    aside: list[Evidence]
    conflicts: list[Conflict]

    def text(self) -> str:
        return build_classifier_input(
            self.question, self.scope, self.kept, self.aside, self.conflicts, legacy=True
        )


def groups(rng: Random) -> list[Group]:
    names = [a + b for a in NAMES for b in ENDS]
    rng.shuffle(names)
    result = []
    for i, name in enumerate(names):
        kind, topic, unit = TOPICS[i % len(TOPICS)]
        choices = range(500, 5500, 50) if unit == "money" else range(2, 21)
        result.append(
            Group(
                f"{name} {kind}",
                topic,
                unit,
                rng.randint(2016, 2024),
                tuple(rng.sample(choices, 4)),
                rng.choice(SOURCES),
            )
        )
    rng.shuffle(result)
    return result


def document(
    g: Group,
    version: int,
    ref: date,
    rng: Random,
    *,
    related: bool = True,
    missing: bool = False,
) -> Evidence:
    """§10.1. Versions 0 and 1 are bounded, 2 and 3 are competing open rules."""
    start = date(g.year + min(version, 2) * 3, 1, 1)
    end = date(start.year + 1, 12, 31) if version < 2 else None
    state = "expired" if end and end < ref else "future" if start > ref else "valid"
    value = g.values[version]
    span = (
        rng.choice([f"₹{value:,}", f"Rs. {value}", f"{value} rupees"])
        if g.unit == "money"
        else f"{value} {g.unit}"
    )
    text = rng.choice(STYLES).format(e=g.entity, a=g.topic, v=span)
    if missing:
        text = rng.choice(
            [
                "{e} reviews the {a} every {n} months.",
                "Contact {e} about the {a}. Replies take {n} business days.",
                "The board at {e} approves the {a} separately.",
                "{e} maintains a separate schedule for the {a}.",
            ]
        ).format(e=g.entity, a=g.topic, n=rng.randint(2, 9))
    key = f"{g.entity}-{version}-{'notice' if missing else 'rule'}"
    a = authority(g.source)
    return Evidence(
        id=0,
        doc_id=key,
        chunk_id=key + "#0",
        title=g.topic,
        issuer=g.entity + (" Finance Board" if version == 3 else " Council"),
        source_type=g.source,
        authority=a,
        published_date=start,
        valid_from=start,
        valid_to=end,
        validity_state=state,
        set_aside_reason=None if state == "valid" else state,
        snippet=text,
        answer_span=None if missing else span,
        scores=ScoreBreakdown(
            R=float(related),
            E=float(related and not missing),
            T=float(state == "valid"),
            A=a,
            C=0,
            S=0,
        ),
    )


def assemble(g: Group, label: Status, pool: list[Group], rng: Random) -> Example:
    """§§8.6,10.1. Choose a snapshot before moving any expired evidence."""
    year = g.year + 6 + rng.randrange(3)
    mode = "implicit_now"
    if label == Status.OUTDATED:
        year = g.year + 5
    if label == Status.PERIOD_SPECIFIC:
        mode = rng.choice(["implicit_now", "explicit_point", "explicit_range"])
        year = g.year + 3 + rng.randrange(2)
    ref = date(year, rng.randint(1, 12), rng.randint(1, 28))
    scope = TemporalScope(kind=mode, reference_date=ref)
    q = rng.choice(QUESTIONS).format(a=g.topic, e=g.entity)
    if mode != "implicit_now":
        if mode == "explicit_range":
            scope.start, scope.end = date(year, 1, 1), date(year, 12, 31)
            prefix = f"In {year}"
        else:
            prefix = "As of " + ref.strftime(
                rng.choice(["%d %B %Y", "%Y-%m-%d", "%b %d, %Y"])
            )
        q = f"{prefix}, {q[0].lower()}{q[1:]}"
    kept = []
    aside = []
    conflicts = []
    if label == Status.OUTDATED:
        aside.append(document(g, 1, ref, rng))
    elif label != Status.UNSUPPORTED:
        kept.append(
            document(
                g,
                1 if label == Status.PERIOD_SPECIFIC else 2,
                ref,
                rng,
                missing=label == Status.INSUFFICIENT,
            )
        )
        if label == Status.CONTESTED:
            kept.append(document(g, 3, ref, rng))
            a, b = kept
            a.scores.C = b.scores.C = 1
            conflicts.append(
                Conflict(
                    chunk_a=a.chunk_id,
                    chunk_b=b.chunk_id,
                    sentence_a=a.snippet,
                    sentence_b=b.snippet,
                    contradiction_prob=1,
                    resolved=False,
                )
            )
        if (
            label in {Status.CURRENT, Status.PERIOD_SPECIFIC, Status.CONTESTED}
            and rng.random() < 0.5
        ):
            aside.append(document(g, 0, ref, rng))
    noise = rng.sample(
        [other for other in pool if other.topic != g.topic],
        rng.randint(1, min(3, 4 - len(kept))),
    )
    for other in noise:
        # Pick a valid version of the distractor at this snapshot.
        valid = [
            i
            for i in (0, 1, 2)
            if other.year + 3 * i <= year and (i == 2 or year < other.year + 3 * i + 2)
        ]
        item = document(
            other, rng.choice(valid) if valid else 0, ref, rng, related=False
        )
        if item.set_aside_reason:
            if len(aside) < 2:
                aside.append(item)
        else:
            kept.append(item)
    for i, item in enumerate(kept, 1):
        item.id = i
    return Example(g, label, q, scope, kept, aside, conflicts)


def examples(seed: int = 42) -> Iterator[tuple[str, Example]]:
    rng = Random(seed)
    all_groups = groups(rng)
    for split, pool in [
        ("train", all_groups[:800]),
        ("val", all_groups[800:900]),
        ("test", all_groups[900:]),
    ]:
        pairs = [(g, label) for g in pool for label in Status]
        rng.shuffle(pairs)
        for g, label in pairs:
            yield split, assemble(g, label, pool, rng)


def main() -> None:
    out = ROOT / "data/synthetic"
    out.mkdir(parents=True, exist_ok=True)
    rows: dict[str, list[dict[str, str]]] = {"train": [], "val": [], "test": []}
    sample = []
    counts: Counter[str] = Counter()
    longest = 0
    for i, (split, ex) in enumerate(examples()):
        row = {
            "id": f"s{i:04}",
            "group": ex.group.key,
            "label": ex.label.value,
            "text": ex.text(),
        }
        longest = max(longest, token_count(row["text"]))
        rows[split].append(row)
        if counts[ex.label] < 10:
            sample.append(row)
        counts[ex.label] += 1
    stats = {
        "seed": 42,
        "max_tokens": longest,
        "classes": counts,
        "splits": {
            s: {
                "rows": len(rs),
                "groups": len({r["group"] for r in rs}),
                "classes": Counter(r["label"] for r in rs),
            }
            for s, rs in rows.items()
        },
    }
    (out / "stats.json").write_text(json.dumps(stats, indent=2, sort_keys=True) + "\n")
    for name, records in {**rows, "sample": sample}.items():
        (out / f"{name}.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
        )


if __name__ == "__main__":
    main()
