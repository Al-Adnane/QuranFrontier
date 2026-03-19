"""Tests for AlShahidObservationTheory (QSM-428)."""
import pytest
from science.al_shahid_observation_theory.al_shahid_observation_theory import AlShahidObservationTheory


@pytest.fixture
def model():
    return AlShahidObservationTheory()


def test_model_id(model):
    assert model.model_id == "QSM-428"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"


def test_estimate_converges(model):
    result = model.compute({"hidden_state": 7.0, "measurement_noise": 0.5, "n_measurements": 50, "seed": 0})
    assert abs(result["final_estimate"] - 7.0) < 2.0


def test_uncertainty_decreases(model):
    result = model.compute({"hidden_state": 3.0, "measurement_noise": 1.0, "n_measurements": 20, "seed": 1})
    assert result["uncertainty"] < 100.0


def test_shahid_score_range(model):
    result = model.compute({"hidden_state": 5.0, "measurement_noise": 1.0, "n_measurements": 15, "seed": 2})
    assert 0.0 < result["shahid_score"] < 1.0


def test_estimates_length(model):
    result = model.compute({"hidden_state": 4.0, "measurement_noise": 0.5, "n_measurements": 8, "seed": 3})
    assert len(result["estimates"]) == 8


def test_get_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list) and len(eqs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-428"
