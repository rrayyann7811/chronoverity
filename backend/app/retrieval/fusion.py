"""First-stage rank fusion."""


def rrf(*rankings: list[str], k: int = 60) -> dict[str, float]:
    """§3 step 2. Sum 1/(k + one-based rank) across lists containing each chunk."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, key in enumerate(ranking, 1):
            scores[key] = scores.get(key, 0) + 1 / (k + rank)
    return dict(sorted(scores.items(), key=lambda pair: -pair[1]))
