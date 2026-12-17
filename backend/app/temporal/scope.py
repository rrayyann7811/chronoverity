"""Detect bounded date expressions before parsing (§3 step 1)."""

import calendar
import re
from datetime import date, timedelta

import dateparser

from app.schemas import TemporalScope

_MONTH = "|".join([*calendar.month_name[1:], *calendar.month_abbr[1:], "Sept"])
_YEAR = r"\d{4}"
_EXPR = re.compile(
    rf"(?<![\w#₹])(?:(?P<op>as of|on|by|in|before|after|since)\s+)?"
    rf"(?P<value>(?P<full>{_YEAR}-\d{{1,2}}-\d{{1,2}}|\d{{1,2}}/\d{{1,2}}/{_YEAR}|\d{{1,2}}\s+(?:{_MONTH})\s+{_YEAR})"
    rf"|(?P<academic>(?:AY\s*)?{_YEAR}[-–](?:\d{{4}}|\d{{2}}))"
    rf"|(?P<month>(?:{_MONTH})\s+{_YEAR})|(?P<relative>this year|last year)"
    rf"|(?P<year>{_YEAR}))(?!\w|\s*%|\.\d)",
    re.IGNORECASE,
)
_EXCLUDED = re.compile(
    r"(?:₹|#|\b(?:rs\.?|inr|room|block|no\.?|id|cgpa))\s*$|\d[.,/]$", re.IGNORECASE
)
_NOW = re.compile(r"\b(now|currently|at present|today)\b", re.IGNORECASE)


def _bounds(match: re.Match[str], today: date) -> tuple[date, date]:
    value = match["value"].lower()
    if match["full"]:
        if "-" in value:
            point = date(*map(int, value.split("-")))
        else:
            parsed = dateparser.parse(
                value, languages=["en"], settings={"DATE_ORDER": "DMY"}
            )
            if not parsed:
                raise ValueError(value)
            point = parsed.date()
        return point, point
    if match["academic"]:
        year, suffix = re.findall(r"\d+", value)
        y = int(year)
        if not str(y + 1).endswith(suffix):
            raise ValueError(value)
        return date(y, 7, 1), date(y + 1, 6, 30)
    if match["month"]:
        name, year = value.split()
        month = list(calendar.month_abbr).index(name[:3].title())
        y = int(year)
        return date(y, month, 1), date(y, month, calendar.monthrange(y, month)[1])
    y = today.year - (value == "last year") if match["relative"] else int(value)
    return date(y, 1, 1), date(y, 12, 31)


def parse_scope(
    question: str, as_of: date | None = None, today: date | None = None
) -> TemporalScope:
    """Use explicit calendar expressions first, then the request clock (§3)."""
    today = today or date.today()
    for match in _EXPR.finditer(question):
        if _EXCLUDED.search(question[: match.start("value")]):
            continue
        try:
            start, end = _bounds(match, today)
        except ValueError:
            continue
        if not 1990 <= start.year <= end.year <= 2100:
            continue
        op = (match["op"] or "").lower()
        if op == "before":
            end = start - timedelta(days=1)
            start = None
        elif op in ("since", "after"):
            end = today
        elif match["full"] or (op == "as of" and match["year"]):
            point = today if match["year"] and end.year == today.year else end
            return TemporalScope(
                kind="explicit_point", reference_date=point, matched_text=match[0]
            )
        return TemporalScope(
            kind="explicit_range",
            start=start,
            end=end,
            reference_date=min(end, today),
            matched_text=match[0],
        )
    now = _NOW.search(question)
    return TemporalScope(
        kind="implicit_now",
        reference_date=as_of or today,
        matched_text=now[0] if now else None,
    )


def content_query(question: str, scope: TemporalScope) -> str:
    """§3 step 1. Remove the matched expression and any stranded date connector."""
    if not scope.matched_text:
        return question
    left, sep, right = question.partition(scope.matched_text)
    if not sep:
        return question
    left = re.sub(
        r"\b(?:as of|in|on|by|for|during|since|after|before|at|of)\s*$",
        "",
        left,
        flags=re.IGNORECASE,
    )
    if not left.strip():
        right = right.lstrip(", ")
    query = " ".join((left + " " + right).split())
    return re.sub(r"\s+([?.!,])", r"\1", query)
