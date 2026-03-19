"""Tests for MusaStaffBifurcation (QSM-417)."""
import pytest
from science.musa_staff_bifurcation.musa_staff_bifurcation import MusaStaffBifurcation


@pytest.fixture
def model():
    return MusaStaffBifurcation()


def test_model_id(model):
    assert model.model_id == "QSM-417"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"


def test_positive_r_converges(model):
    result = model.compute({"param": 1.0, "x0": 0.1, "n_steps": 200, "dt": 0.05})
    assert result["trajectory"][-1] > 0.8


def test_negative_r_converges(model):
    result = model.compute({"param": -1.0, "x0": 0.5, "n_steps": 200, "dt": 0.05})
    assert result["trajectory"][-1] < 0.2


def test_fixed_points(model):
    result = model.compute({"param": 0.5, "x0": 0.3, "n_steps": 10})
    assert 0.0 in result["fixed_points"]
    assert 1.0 in result["fixed_points"]


def test_bifurcation_type_positive(model):
    result = model.compute({"param": 2.0, "x0": 0.5, "n_steps": 10})
    assert "positive" in result["bifurcation_type"]


def test_musa_score_range(model):
    result = model.compute({"param": 1.0, "x0": 0.2, "n_steps": 50})
    assert 0.0 <= result["musa_score"] <= 1.0


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-417"
