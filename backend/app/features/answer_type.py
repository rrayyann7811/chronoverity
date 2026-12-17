"""Question shape and answer-span requirements (§8.4)."""

import re
from typing import Literal

AnswerType = Literal["NUMERIC", "DATE", "ANY"]
_DATE_QUERY = re.compile(
    r"\b(?:when|(?:which|what)(?:\s+\w+){0,3}\s+(?:date|year))\b", re.IGNORECASE
)
_NUMBER_QUERY = re.compile(
    r"\b(?:how (?:much|many)|minimum|maximum|what\b.*?\b(?:fees?|percentage|cgpa|cut[ -]?off|amount|cost|price|number|rate|charge))\b",
    re.IGNORECASE,
)
_DATE = re.compile(
    r"\b(?:19|20|21)\d{2}\b|\b\d{1,2}[/-]\d{1,2}[/-]\d{2}\b|"
    r"\b(?:\d{1,2}(?:st|nd|rd|th)?\s+)?(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b",
    re.IGNORECASE,
)


def expected_type(question: str) -> AnswerType:
    if _DATE_QUERY.search(question):
        return "DATE"
    if _NUMBER_QUERY.search(question):
        return "NUMERIC"
    return "ANY"


def matches(kind: AnswerType, span: str | None) -> bool:
    text = span or ""
    if kind == "NUMERIC":
        return bool(re.search(r"\d", text))
    if kind == "DATE":
        return bool(_DATE.search(text) and re.search(r"\d", text))
    return True
