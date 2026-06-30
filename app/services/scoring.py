"""Weighted-score, verdict, and score-capping engine.

Pure functions over the rubric + per-dimension raw scores so the logic is unit-testable
in isolation from the database. Mirrors the model on presentation slides 8 and 20.
"""

from dataclasses import dataclass

from app.models.enums import Verdict
from app.models.rubric import RubricDimension, RubricProfile
from app.services.default_rubric import CAP_CEILING


@dataclass
class DimensionResult:
    dimension_id: str
    dimension_key: str
    raw_score: int
    weight: float
    weighted_contribution: float
    score_capped: bool
    cap_reason: str | None


@dataclass
class ScoringResult:
    weighted_score: float
    verdict: str
    score_capped: bool
    dimension_results: list[DimensionResult]


def normalize_weights(dimensions: list[RubricDimension]) -> dict[str, float]:
    """Return {dimension_id: normalized_weight} so weights always sum to 1.0."""
    total = sum(d.weight for d in dimensions)
    if total <= 0:
        # Fall back to equal weighting rather than dividing by zero.
        n = len(dimensions) or 1
        return {str(d.id): 1.0 / n for d in dimensions}
    return {str(d.id): d.weight / total for d in dimensions}


def score_assessment(
    profile: RubricProfile,
    raw_scores: dict[str, int],
) -> ScoringResult:
    """Compute the weighted score, applying critical-domain capping, then a verdict.

    Args:
        profile: rubric profile with its `dimensions` loaded.
        raw_scores: {dimension_id (str): raw_score 1-5}.
    """
    weights = normalize_weights(profile.dimensions)
    results: list[DimensionResult] = []
    weighted_total = 0.0
    cap_triggered = False

    for dim in profile.dimensions:
        did = str(dim.id)
        raw = raw_scores.get(did)
        if raw is None:
            continue
        weight = weights[did]
        contribution = raw * weight
        weighted_total += contribution

        capped = dim.score_cap_trigger > 0 and raw <= dim.score_cap_trigger
        reason = None
        if capped:
            cap_triggered = True
            reason = (
                f"Critical domain '{dim.label}' scored {raw} "
                f"(<= cap trigger {dim.score_cap_trigger}); overall score capped at {CAP_CEILING}."
            )
        results.append(
            DimensionResult(
                dimension_id=did,
                dimension_key=dim.dimension_key,
                raw_score=raw,
                weight=weight,
                weighted_contribution=round(contribution, 4),
                score_capped=capped,
                cap_reason=reason,
            )
        )

    final_score = round(weighted_total, 2)
    if cap_triggered:
        final_score = min(final_score, CAP_CEILING)

    return ScoringResult(
        weighted_score=final_score,
        verdict=decide_verdict(final_score, profile),
        score_capped=cap_triggered,
        dimension_results=results,
    )


def decide_verdict(score: float, profile: RubricProfile) -> str:
    if score >= profile.approve_threshold:
        return Verdict.APPROVE
    if score >= profile.conditional_threshold:
        return Verdict.APPROVE_WITH_CONDITIONS
    return Verdict.REJECT
