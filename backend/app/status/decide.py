"""Rule, classifier and confidence-gated decisions (§10.3)."""

from app.config import get_settings
from app.schemas import AnswerStatus, Conflict, Evidence, StatusDecision, TemporalScope
from app.status.classifier import Classifier, Prediction, get_classifier
from app.status.features import build_classifier_input
from app.status.rules import Result, apply_status, expired_sources


def combine(
    rule: StatusDecision, prediction: Prediction, mode: str, threshold: float
) -> StatusDecision:
    """§10.3. Classifier mode is pure argmax. Hybrid protects unsupported queries."""
    label, probs = prediction
    confidence = probs[label]
    decision = rule.model_copy(deep=True)
    decision.classifier_status = label
    decision.classifier_probs = probs
    decision.reasons.append(f"Classifier predicted {label.value} ({confidence:.3f}).")
    if mode == "hybrid":
        decision.source = "hybrid"
        if rule.status == AnswerStatus.UNSUPPORTED:
            decision.reasons.append(
                "Rules found no relevant evidence. UNSUPPORTED is final."
            )
            return decision
        if confidence < threshold:
            decision.reasons.append(
                f"Below {threshold:.2f} confidence. Retained rule decision."
            )
            return decision
        decision.reasons.append(f"Classifier met the {threshold:.2f} threshold.")
    else:
        decision.source = "classifier"
    decision.status = label
    decision.confidence = confidence
    return decision


def decide(
    scope: TemporalScope,
    evidence: list[Evidence],
    set_aside: list[Evidence],
    conflicts: list[Conflict],
    *,
    question: str = "",
    classifier: Classifier | None = None,
) -> Result:
    """§10.3. Format pre-decision evidence and promote expired sources only for OUTDATED."""
    cfg = get_settings()
    if cfg.STATUS_MODE == "rules":
        return apply_status(scope, evidence, set_aside, conflicts)
    model = classifier or get_classifier()
    if model is None:
        result = apply_status(scope, evidence, set_aside, conflicts)
        result[0].reasons.append("classifier not available")
        return result
    prediction = model.predict(
        build_classifier_input(question, scope, evidence, set_aside, conflicts)
    )
    rule, _, _ = apply_status(scope, evidence, set_aside, conflicts)
    decision = combine(rule, prediction, cfg.STATUS_MODE, cfg.CLASSIFIER_MIN_CONFIDENCE)
    if decision.status == AnswerStatus.OUTDATED:
        evidence, set_aside = expired_sources(set_aside)
    return decision, evidence, set_aside
