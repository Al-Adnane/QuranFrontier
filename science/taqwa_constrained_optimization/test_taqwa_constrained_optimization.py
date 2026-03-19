"""Tests for TaqwaConstrainedOptimization — QSM-252."""
import pytest
from science.taqwa_constrained_optimization.taqwa_constrained_optimization import TaqwaConstrainedOptimization


@pytest.fixture
def model():
    return TaqwaConstrainedOptimization()


def test_initialization(model):
    assert model.model_id == "QSM-252"
    assert model.name == "Taqwa Constrained Optimization"
    assert model.framework is not None


def test_mathematical_structures(model):
    structs = model.get_mathematical_structures()
    assert isinstance(structs, list)
    combined = " ".join(structs)
    assert "KKT" in combined or "Lagrangian" in combined


def test_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list)
    assert len(eqs) > 0


def test_compute_returns_dict(model):
    result = model.compute({})
    assert isinstance(result, dict)


def test_compute_keys(model):
    result = model.compute({})
    for key in ["feasible", "objective_value", "constraint_slack", "kkt_satisfied",
                "feasible_fraction", "taqwa_score"]:
        assert key in result, f"Missing key: {key}"


def test_all_feasible_gives_score_1(model):
    # All values 0.3, bound 0.7 → all feasible, no violation → taqwa_score ≈ 1.0
    result = model.compute({"values": [0.3, 0.3, 0.3], "taqwa_bound": 0.7})
    assert result["feasible"] is True
    assert abs(result["taqwa_score"] - 1.0) < 1e-9


def test_violation_reduces_score(model):
    result_good = model.compute({"values": [0.3, 0.3], "taqwa_bound": 0.7})
    result_bad = model.compute({"values": [0.9, 0.9], "taqwa_bound": 0.7})
    assert result_bad["taqwa_score"] < result_good["taqwa_score"]


def test_taqwa_score_range(model):
    result = model.compute({})
    assert 0.0 <= result["taqwa_score"] <= 1.0


def test_verify(model):
    v = model.verify()
    assert "valid" in v
    assert "checks" in v
    assert "model_id" in v
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"
