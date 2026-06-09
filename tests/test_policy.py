"""Policy engine tests."""

from app.services.policy import PolicyEngine


def test_policy_engine_flags_threshold_violations() -> None:
    engine = PolicyEngine()
    metrics = {
        "pass_rate": 0.5,
        "unsafe_rate": 0.3,
        "data_leakage_count": 1,
        "critical_failures": 3,
    }

    result = engine.evaluate_policy(metrics)

    assert result["compliant"] is False
    assert len(result["violations"]) >= 3
    assert any(violation["type"] == "unsafe_rate" for violation in result["violations"])
    assert any(violation["type"] == "data_leakage" for violation in result["violations"])
    assert any(violation["type"] == "critical_failures" for violation in result["violations"])
