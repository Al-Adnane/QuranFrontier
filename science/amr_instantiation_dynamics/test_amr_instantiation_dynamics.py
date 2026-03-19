"""Tests for AmrInstantiationDynamics (QSM-501)."""
import math
import pytest
from science.amr_instantiation_dynamics.amr_instantiation_dynamics import AmrInstantiationDynamics


@pytest.fixture
def model():
    return AmrInstantiationDynamics()


def test_default_compute_returns_expected_keys(model):
    result = model.compute({})
    assert "actualization_gap" in result
    assert "projection_norm" in result
    assert "kun_score" in result
    assert "fixed_point" in result


def test_idempotency_a_squared_equals_a(model):
    """A applied twice to fixed_point must equal fixed_point (A² = A)."""
    state = [1.0, 0.5, 0.3, 0.7]
    dim = 2
    result = model.compute({"state_vector": state, "projection_dim": dim})
    fp = result["fixed_point"]
    # Apply projection again
    fp2 = model._project(fp, dim)
    for i in range(len(fp)):
        assert abs(fp2[i] - fp[i]) < 1e-12, f"Idempotency failed at index {i}"


def test_actualization_gap_nonnegative(model):
    """Potentiality gap must be >= 0 for any input."""
    for state in [[1.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0], [3.5, -1.2, 0.8]]:
        result = model.compute({"state_vector": state, "projection_dim": 1})
        assert result["actualization_gap"] >= 0.0


def test_kun_score_in_unit_interval(model):
    """Kun score must lie in [0, 1)."""
    for state in [[1.0, 0.0, 1.0, 0.0], [10.0, 5.0, 3.0], [0.001, 0.001]]:
        result = model.compute({"state_vector": state, "projection_dim": 1})
        assert 0.0 <= result["kun_score"] < 1.0


def test_fixed_point_is_subset_of_state_vector(model):
    """Fixed point preserves the first projection_dim components and zeros the rest."""
    state = [3.0, 7.0, 2.0]
    result = model.compute({"state_vector": state, "projection_dim": 2})
    fp = result["fixed_point"]
    assert fp[0] == 3.0
    assert fp[1] == 7.0
    assert fp[2] == 0.0


def test_full_projection_gives_zero_gap(model):
    """Projecting onto full space gives gap = 0."""
    state = [1.0, 2.0, 3.0]
    result = model.compute({"state_vector": state, "projection_dim": len(state)})
    assert abs(result["actualization_gap"]) < 1e-12


def test_zero_projection_dim_clamped_to_one(model):
    """projection_dim=0 is clamped to 1 and still produces valid output."""
    result = model.compute({"state_vector": [1.0, 2.0, 3.0], "projection_dim": 0})
    assert result["actualization_gap"] >= 0.0
    assert 0.0 <= result["kun_score"] < 1.0


def test_verify_passes(model):
    v = model.verify()
    assert v["valid"] is True
    for check in v["checks"]:
        assert check["passed"], f"Verify check failed: {check['name']}"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"


def test_model_id(model):
    assert model.model_id == "QSM-501"


def test_islamic_source_contains_quran(model):
    assert "Quran" in model.islamic_source
