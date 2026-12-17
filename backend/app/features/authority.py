"""Source authority (§8.3)."""

AUTHORITY = {
    "regulator": 1.0,
    "official_policy": 0.9,
    "official_circular": 0.85,
    "department_notice": 0.7,
    "news": 0.5,
    "blog": 0.3,
    "forum": 0.2,
}


def authority(source_type: str, override: float | None = None) -> float:
    """§8.3. Use an explicit authority, including zero, before the table value."""
    if source_type not in AUTHORITY:
        raise ValueError(f"Unknown source_type: {source_type}")
    return AUTHORITY[source_type] if override is None else override
