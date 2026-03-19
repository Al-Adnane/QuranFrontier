"""Tests for AlMalikControlTheory (QSM-422)."""
import pytest
from science.al_malik_control_theory.al_malik_control_theory import AlMalikControlTheory


@pytest.fixture
def model():
    return AlMalikControlTheory()


def test_model_id(model):
    assert model.model_id == "QSM-422"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"


def test_lqr_stabilises(model):
    result = model.compute({"A": 0.9, "B": 1.0, "Q": 1.0, "R": 0.1, "x0": 10.0, "n_steps": 50})
    assert abs(result["trajectory"][-1]) < abs(result["trajectory"][0])


def test_gain_positive(model):
    result = model.compute({"A": 0.9, "B": 1.0, "Q": 1.0, "R": 0.1, "x0": 5.0, "n_steps": 20})
    assert result["optimal_gain"] > 0


def test_malik_score_range(model):
    result = model.compute({"A": 0.9, "B": 1.0, "Q": 1.0, "R": 0.1, "x0": 5.0, "n_steps": 20})
    assert 0.0 < result["malik_score"] < 1.0


def test_trajectory_length(model):
    result = model.compute({"A": 0.9, "B": 1.0, "Q": 1.0, "R": 0.1, "x0": 5.0, "n_steps": 10})
    assert len(result["trajectory"]) == 11  # x0 + 10 steps


def test_get_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list) and len(eqs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-422"
