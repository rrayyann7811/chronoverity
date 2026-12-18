"""Seeded policy timelines and questions with independent labels (§§6.1,10.1)."""

from dataclasses import dataclass
from pathlib import Path
from random import Random

import yaml
from app.schemas import AnswerStatus as S

# Service order is shuffled independently of the scenario assignment.
ORGS = {
    "neelvan": (
        "Neelvan Community Hospital",
        "Pune",
        "ambulance booking|home nursing|blood storage|pathology collection|dental imaging|prosthetic fitting|patient transport|physiotherapy|overnight attendant pass|nutrition consultation|medical record copy|eye screening|day surgery booking|dialysis transport|oxygen cylinder hire|wheelchair rental|hearing aid fitting|home sample pickup|vaccination appointment|rehabilitation session|visitor accommodation",
    ),
    "rivat": (
        "Rivat Municipal Corporation",
        "Surat",
        "water tanker delivery|building plan inspection|sewer connection|road excavation permit|street vending licence|park pavilion hire|tree pruning|festival stall booking|house number plate|bulk waste collection|public hall reservation|rainwater inspection|drain clearance|trade licence|mobile kiosk permit|signboard approval|dog registration|market shed rental|fire clearance|plot survey|compost bin delivery",
    ),
    "tulsi": (
        "Tulsi Craft Cooperative",
        "Jaipur",
        "loom rental|fabric dyeing|weaving workshop|kiln booking|ceramic glazing|artisan exhibition stall|thread testing|block printing|pattern registration|embroidery training|pottery wheel hire|craft certification|tool sharpening|design consultation|leather stamping|yarn dispatch|textile photography|gallery hire|jewellery polishing|basket making session|fabric pressing",
    ),
    "vayun": (
        "Vayun Marine Logistics",
        "Kochi",
        "cargo weighing|container sealing|dock crane hire|coastal freight booking|cold storage|berth allocation|customs document copy|pallet wrapping|warehouse inspection|ship chandlery|forklift rental|cargo survey|jetty access pass|barge reservation|reef navigation escort|container cleaning|dock labour booking|export tagging|marine insurance filing|hazardous goods handling|consignment tracking",
    ),
}
ATTRS = [
    ("standard fee", "basic charge", "money"),
    ("security deposit", "refundable deposit", "money"),
    ("processing time", "processing period", "days"),
    ("cancellation charge", "cancellation fee", "money"),
    ("advance notice period", "minimum notice", "hours"),
    ("priority surcharge", "express service fee", "money"),
]
PATTERNS = [
    "The {a} for {s} is {v}.",
    "For {s}, the {a} comes to {v}.",
    "We set the {s} {a} at {v}.",
    "Applicants for {s} should allow {v} for the {a}.",
    "The approved {a} is {v} for {s}.",
    "Under this schedule, {s} carries a {a} of {v}.",
    "For each {s} request, the {a} is fixed at {v}.",
    "Please note the {a} of {v} for {s}.",
    "Our office applies a {a} of {v} to {s}.",
    "The published {s} schedule specifies {v} as the {a}.",
]
MISSING = [
    "The {a} for {s} depends on a separate quotation.",
    "Ask the desk about the {s} {a}.",
    "A separate order will determine the {a} for {s}.",
    "The {a} for {s} awaits board approval.",
    "For {s}, check the annexure for the {a}.",
    "The district office confirms the {s} {a} individually.",
    "The {a} varies by case for {s}.",
    "For {s}, a later circular will specify the {a}.",
]
FORMS = [
    "What is the {a} for {s}?",
    "How much is the {s} {a}?",
    "Can you confirm the {a} for {s}?",
    "What {a} applies to {s}?",
    "For {s}, what is the official {a}?",
    "Which {a} is listed for {s}?",
    "Tell me the {a} for {s}.",
    "I need the exact {s} {a}.",
    "What does the schedule say about the {a} for {s}?",
    "How much should I allow for the {a} on a {s} request?",
    "What figure is given for the {s} {a}?",
    "At {org}, what is the {a} for {s}?",
]
ABSENT = [
    "satellite launch",
    "scuba certification",
    "piano tuning",
    "ski lift rental",
    "passport renewal",
    "wildlife safari",
    "ballet lessons",
    "planetarium entry",
    "desert camel ride",
    "planetary telescope hire",
    "violin restoration",
    "radio broadcasting permit",
    "hot air balloon ride",
    "glacier trekking",
    "birdwatching tour",
    "mountain rescue training",
    "horse riding lesson",
    "archery coaching",
]
KINDS = (
    ["version"] * 3
    + ["expired"] * 3
    + ["temporary"] * 2
    + ["dispute"] * 4
    + ["equal"] * 2
    + ["authority"] * 2
    + ["missing"] * 3
    + ["noise"] * 2
)
NOTES = [
    "Submit the signed request at the ward counter or through the regional portal. Keep the acknowledgement slip until the register shows your application as closed. A representative must carry written consent.",
    "Bring a photo identity card and retain the original receipt. The local office accepts UPI and issues a digital acknowledgement. A supervisor checks corrections against the register before closing the file.",
    "Use the district portal to select the nearest counter. Staff can provide forms in Hindi or English. Quote the acknowledgement code on all correspondence and keep a copy for your records.",
    "File a signed declaration with the service coordinator. The cashier accepts payment by bank transfer or UPI. Collect the stamped receipt before leaving and report any discrepancy to the duty officer.",
]


@dataclass(frozen=True)
class Question:
    id: str
    org: str
    group: str
    question: str
    as_of: str
    label: S
    gold: tuple[str, ...]
    scenario: str


def amount(value: int, unit: str, style: int) -> str:
    if unit == "money":
        return [f"₹{value:,}", f"Rs. {value}", f"{value} rupees"][style % 3]
    return f"{value} {unit}"


def write_doc(
    directory: Path,
    org: str,
    service: str,
    kind: str,
    idx: int,
    part: int,
    values: list[int],
    rng: Random,
    probe: str = "",
) -> str:
    name, city, _ = ORGS[org]
    slug = service.replace(" ", "-")
    doc = f"{slug}-{part + 1}"
    versioned = kind == "version"
    start, end = "2024-01-01", None
    if versioned:
        start, end = ("2019-07-01", "2023-06-30") if not part else ("2023-07-01", None)
    elif kind == "expired":
        start, end = "2021-07-01", "2024-06-30"
    elif kind == "temporary":
        start, end = "2026-06-01", "2027-03-31"
    issuer = [
        "Operations Board",
        "Accounts Section",
        "Regional Services",
        "Public Liaison",
    ][idx % 4]
    source = "official_policy"
    if kind in {"dispute", "equal"}:
        issuer = ["Service Directorate", "Finance Division"][part]
        source = "official_circular"
    if kind == "authority" and part:
        issuer = "Local Contributors"
        source = ["blog", "news", "forum"][(idx + list(ORGS).index(org)) % 3]
    title = f"{service.title()} — {rng.choice(['Service Schedule', 'Operating Terms', 'Local Arrangements', 'Application Guide'])}"
    meta = {
        "doc_id": doc,
        "title": title,
        "topic": slug,
        "version": part + 1 if versioned else 1,
        "issuer": issuer,
        "source_type": source,
        "authority": None,
        "published_date": start,
        "valid_from": start,
        "valid_to": end,
        "supersedes": f"{slug}-1" if versioned and part else None,
    }
    clauses = []
    for i, (attr, alias, unit) in enumerate(ATTRS):
        value = values[i]
        if part and (
            kind in {"version", "authority"} or (kind == "dispute" and probe != "equal")
        ):
            value += 250 if unit == "money" else 2
        style = (idx + i + part) % 3
        if kind == "equal" and i == 0:
            value, style = 1500, part + (idx % 2)
        pattern = rng.choice(MISSING if kind == "missing" else PATTERNS)
        if probe == f"removed:{attr}" and kind == "equal":
            pattern = MISSING[(idx + i + part) % len(MISSING)]
        clauses.append(
            pattern.format(
                s=service,
                a=rng.choice((attr, attr, alias)),
                v=amount(value, unit, style),
            )
        )
    rng.shuffle(clauses)
    heading = rng.choice(
        [
            "## Terms and conditions",
            "### I. Service particulars",
            "## Schedule for applicants",
            "### Local rules",
        ]
    )
    notes = rng.sample(NOTES, 2)
    body = f"# {title}\n\n{name}, {city}\nIssued by {issuer}\nDate of publication {start}\n\n{heading}\n\n"
    body += "\n".join(f"{n}. {c}" for n, c in enumerate(clauses, 1))
    body += f"\n\n## Filing instructions\n\n{notes[0]}\n\nA duplicate receipt costs ₹{rng.choice([20, 30, 40])}. The records counter opens at 9 am on working days. This copying charge is independent of the service terms.\n\n{notes[1]}\n"
    (directory / f"{doc}.md").write_text(
        "---\n"
        + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True)
        + "---\n"
        + body
    )
    return doc


def corpus(
    directory: Path, org: str, seed: int = 42, probe: str = ""
) -> list[Question]:
    """§10.1. Assign labels from timelines before observing any model output."""
    directory.mkdir(parents=True, exist_ok=True)
    rng = Random(f"{seed}:{org}")
    name, _, topics = ORGS[org]
    services = topics.split("|")
    rng.shuffle(services)
    result = []

    def ask(
        service: str, index: int, label: S, ids: tuple[str, ...], scenario: str
    ) -> None:
        attr, alias, _ = ATTRS[index]
        for j, form in enumerate(FORMS):
            q = form.format(
                org=name, s=service, a=alias if rng.random() < 0.3 else attr
            )
            if scenario in {"range", "past"}:
                when = (
                    "in 2023"
                    if scenario == "range"
                    else rng.choice(
                        [
                            "in 2021",
                            "in 2021-22",
                            "as of 2022-05-01",
                            "on 15 March 2022",
                        ]
                    )
                )
                q = f"{q[:-1]} {when}{q[-1]}"
            elif scenario == "temporary" and j % 3 == 0:
                q = f"{q[:-1]} as of 2026-09-15{q[-1]}"
            result.append(
                Question(
                    f"{org}-{len(result):04}",
                    org,
                    f"{org}/{service}/{attr}",
                    q,
                    rng.choice(["2026-09-10", "2026-12-15", "2027-02-08"]),
                    label,
                    ids,
                    scenario,
                )
            )

    for idx, (service, kind) in enumerate(zip(services, KINDS, strict=True)):
        values = [
            rng.randrange(8, 90) * 50 if unit == "money" else rng.randrange(2, 18)
            for _, _, unit in ATTRS
        ]
        count = 2 if kind in {"version", "dispute", "equal", "authority"} else 1
        ids = tuple(
            write_doc(directory, org, service, kind, idx, part, values, rng, probe)
            for part in range(count)
        )
        if kind == "version":
            for i in range(2):
                ask(service, i, S.CURRENT, ids[1:], kind)
                ask(service, i, S.PERIOD_SPECIFIC, ids, "range")
                ask(service, i + 2, S.PERIOD_SPECIFIC, ids[:1], "past")
        elif kind != "noise":
            label, n = {
                "expired": (S.OUTDATED, 6),
                "temporary": (S.PERIOD_SPECIFIC, 3),
                "dispute": (S.CONTESTED, 5 if idx < 10 else 4),
                "equal": (S.CURRENT, 3),
                "authority": (S.CURRENT, 3),
                "missing": (S.INSUFFICIENT, 6),
            }[kind]
            for i in range(n):
                ask(service, i, label, ids, kind)
    for i, service in enumerate(ABSENT):
        ask(service, (i + list(ORGS).index(org)) % 6, S.UNSUPPORTED, (), "absent")
    return result
