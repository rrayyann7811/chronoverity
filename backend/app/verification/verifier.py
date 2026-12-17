"""Batched entailment checks against evidence and its validity metadata (§8.8)."""

from app.conflict.nli import NLI, get_nli
from app.db.models import Chunk
from app.schemas import Claim, Evidence, Verification
from app.text import model_text, split_sentences
from app.verification.claims import split_claims


def premises(e: Evidence) -> list[str]:
    """§8.8. Contiguous windows of one to three sentences plus one metadata premise."""
    sentences = split_sentences(model_text(Chunk(text=e.snippet)))
    windows = [
        " ".join(sentences[i : i + n])
        for n in (1, 2, 3)
        for i in range(len(sentences) - n + 1)
    ]
    windows.append(
        f"This document was issued by {e.issuer} on {e.published_date} and is valid from {e.valid_from or 'an unknown date'} to {e.valid_to or 'further notice'}."
    )
    return windows


def verify(
    answer: str, evidence: list[Evidence], nli: NLI | None = None
) -> Verification:
    """§8.8. Take each factual claim's best entailment and average binary support."""
    claims = []
    windows = {e.id: premises(e) for e in evidence}
    pairs = []
    owners = []
    sentences = split_claims(answer, len(evidence))
    for sentence in sentences:
        claim = Claim(
            text=sentence.text,
            kind=sentence.kind,
            supported=False,
            entailment=0,
            evidence_id=None,
        )
        claims.append(claim)
        if sentence.kind == "meta":
            continue
        for source in sentence.citations or windows.keys():
            for premise in windows[source]:
                pairs.append((premise, claim.text))
                owners.append((claim, source))
    if pairs:
        results = (nli or get_nli()).predict(pairs)
        for (claim, source), row in zip(owners, results, strict=True):
            if claim.evidence_id is None or row["entailment"] > claim.entailment:
                claim.entailment = row["entailment"]
                claim.evidence_id = source
                claim.supported = claim.entailment >= 0.5
    for claim, sentence in zip(claims, sentences, strict=True):
        claim.citation_repaired = claim.supported and not sentence.citations
    factual = [c for c in claims if c.kind == "factual"]
    rate = sum(c.supported for c in factual) / len(factual) if factual else 0.0
    return Verification(
        claims=claims, support_rate=rate, passed=rate >= 0.5, regenerated=False
    )


def repair_citations(answer: str, result: Verification, count: int) -> str:
    """§8.8. Cite only supported, previously uncited factual sentences."""
    if not any(c.citation_repaired for c in result.claims):
        return answer
    parts = []
    for sentence, claim in zip(split_claims(answer, count), result.claims, strict=True):
        text = sentence.original
        if claim.citation_repaired:
            end = text[-1] if text.endswith((".", "!", "?")) else ""
            text = f"{text.removesuffix(end)} [{claim.evidence_id}]{end}"
        parts.append(text)
    return " ".join(parts)
