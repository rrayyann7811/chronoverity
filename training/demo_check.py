"""Exercise all dated examples through the rules pipeline (§3, §8.8)."""

import json
import logging
from time import perf_counter

from app.config import ROOT, get_settings
from app.generation.citations import validate_citations
from app.generation.diagnostics import attempts
from app.generation.llm import LLM, MockLLM, get_llm
from app.pipeline import ask
from app.schemas import AnswerStatus, AskRequest

logger = logging.getLogger(__name__)
RESULTS = ROOT / "results"


def run(name: str, llm: LLM, examples: list[dict[str, str]], lines: list[str]) -> bool:
    rows = []
    correct = 0
    ok = True
    saved = set()
    for row in examples:
        request = AskRequest(question=row["question"], as_of=row["as_of"])
        start = perf_counter()
        rates: list[float] = []
        token = attempts.set(rates)
        try:
            result = ask(request, llm=llm)
        finally:
            attempts.reset(token)
        elapsed = (perf_counter() - start) * 1000
        correct += result.status.value == row["status"]
        check = result.verification
        if validate_citations(result.answer, len(result.evidence)) != result.answer:
            ok = False
        if (
            name != "mock"
            and result.status != AnswerStatus.UNSUPPORTED
            and (not check or not check.passed or check.support_rate < 0.5)
        ):
            ok = False
        answer = " ".join(result.answer.split())[:160].replace("|", "\\|")
        rate = f"{check.support_rate:.3f}" if check else "—"
        first = f"{rates[0]:.3f}" if rates else "—"
        fallback = (
            "**True**" if check and check.regenerated and not check.passed else "False"
        )
        rows.append(
            f"| {request.question} | {row['status']} | {result.status.value} | {answer} | {rate} | {first} | {fallback} | {check.passed if check else '—'} | {check.regenerated if check else '—'} | {elapsed:.0f} |"
        )
        if (
            result.status in (AnswerStatus.OUTDATED, AnswerStatus.CONTESTED)
            and result.status not in saved
        ):
            (RESULTS / f"demo_{name}_{result.status.value.lower()}.json").write_text(
                result.model_dump_json(indent=2) + "\n"
            )
            saved.add(result.status)
    lines.extend(
        [
            f"## {name} — {correct}/{len(examples)}",
            "",
            "| Question | Expected | Actual | Answer (160 chars) | Support | first_attempt_support | fallback_used | passed | Regenerated | ms |",
            "|---|---|---|---|---:|---:|---|---|---|---:|",
            *rows,
            "",
        ]
    )
    return correct == len(examples) and ok


def main() -> None:
    settings = get_settings()
    examples = json.loads((ROOT / "data/eval/examples.json").read_text())
    lines = [
        "# End-to-end demo check",
        "",
        "Rules mode. Latencies include cold starts and verification. Support scores the displayed answer. Failed generations are retried once. **True** in fallback_used marks extractive replacement. Unsupported questions skip verification.",
        "",
    ]
    ok = run("mock", MockLLM(), examples, lines)
    if settings.OPENAI_COMPAT_API_KEY.strip() and settings.LLM_PROVIDER != "mock":
        ok = run("real", get_llm(), examples, lines) and ok
    else:
        lines.append(
            "Real generation skipped because no API key or real provider was configured."
        )
    report = "\n".join(lines).rstrip() + "\n"
    (RESULTS / "demo_check.md").write_text(report)
    logger.info("\n%s", report)
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
