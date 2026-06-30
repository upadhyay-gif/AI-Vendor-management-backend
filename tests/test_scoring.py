"""Unit tests for the scoring engine. No database required."""

import uuid
from types import SimpleNamespace

from app.models.enums import Verdict
from app.services.scoring import decide_verdict, normalize_weights, score_assessment


def _dim(key, weight, cap_trigger=0):
    return SimpleNamespace(
        id=uuid.uuid4(),
        dimension_key=key,
        label=key.title(),
        weight=weight,
        score_cap_trigger=cap_trigger,
    )


def _profile(dimensions, approve=4.5, conditional=3.0):
    return SimpleNamespace(
        dimensions=dimensions, approve_threshold=approve, conditional_threshold=conditional
    )


def test_weights_are_normalized():
    dims = [_dim("a", 2), _dim("b", 2)]
    weights = normalize_weights(dims)
    assert abs(sum(weights.values()) - 1.0) < 1e-9
    assert all(abs(w - 0.5) < 1e-9 for w in weights.values())


def test_all_fives_approves():
    dims = [_dim("a", 1), _dim("b", 1)]
    profile = _profile(dims)
    raw = {str(d.id): 5 for d in dims}
    result = score_assessment(profile, raw)
    assert result.weighted_score == 5.0
    assert result.verdict == Verdict.APPROVE
    assert not result.score_capped


def test_critical_domain_caps_overall_score():
    critical = _dim("privacy", 1, cap_trigger=1)
    other = _dim("support", 1)
    profile = _profile([critical, other])
    # Other dimension is perfect, but privacy scores 1 -> overall capped at 2.0.
    raw = {str(critical.id): 1, str(other.id): 5}
    result = score_assessment(profile, raw)
    assert result.score_capped is True
    assert result.weighted_score == 2.0
    assert result.verdict == Verdict.REJECT


def test_conditional_band():
    dims = [_dim("a", 1)]
    profile = _profile(dims)
    raw = {str(dims[0].id): 4}  # weighted = 4.0, between 3.0 and 4.5
    result = score_assessment(profile, raw)
    assert result.verdict == Verdict.APPROVE_WITH_CONDITIONS


def test_decide_verdict_thresholds():
    profile = _profile([], approve=4.5, conditional=3.0)
    assert decide_verdict(4.5, profile) == Verdict.APPROVE
    assert decide_verdict(3.0, profile) == Verdict.APPROVE_WITH_CONDITIONS
    assert decide_verdict(2.99, profile) == Verdict.REJECT
