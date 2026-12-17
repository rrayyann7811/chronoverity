"""Status dispatch (§10.3). Classifier inference belongs to M6."""

from app.config import ROOT, get_settings
from app.schemas import Conflict, Evidence, TemporalScope
from app.status.rules import Result, apply_status


def decide(
    scope: TemporalScope,
    evidence: list[Evidence],
    set_aside: list[Evidence],
    conflicts: list[Conflict],
) -> Result:
    """§10.3. Use deterministic rules until classifier inference is available."""
    cfg = get_settings()
    result = apply_status(scope, evidence, set_aside, conflicts)
    if cfg.STATUS_MODE != "rules":
        path = ROOT / cfg.STATUS_CLASSIFIER_PATH
        result[0].reasons.append(
            "classifier not available"
            if not (path / "config.json").is_file()
            else "classifier inference deferred to M6"
        )
    return result
