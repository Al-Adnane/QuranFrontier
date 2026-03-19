"""Tests for IbrahimSequentialTrials (QSM-416)."""
import math
import pytest
from science.ibrahim_sequential_trials.ibrahim_sequential_trials import IbrahimSequentialTrials


@pytest.fixture
def model():
    return IbrahimSequentialTrials()


def test_model_id(model):
    assert model.model_id == "QSM-416"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"


def test_certain_success(model):
    result = model.compute({"n_trials": 4, "success_probs": [1.0, 1.0, 1.0, 1.0], "seed": 0})
    assert result["trials_passed"] == 4
    assert abs(result["probability_all_pass"] - 1.0) < 1e-9


def test_probability_product(model):
    result = model.compute({"n_trials": 3, "success_probs": [0.5, 0.5, 0.5], "seed": 0})
    assert abs(result["probability_all_pass"] - 0.125) < 1e-9


def test_ibrahim_score_range(model):
    result = model.compute({"n_trials": 5, "success_probs": [0.8] * 5, "seed": 7})
    assert 0.0 < result["ibrahim_score"] < 1.0


def test_expected_trials_positive(model):
    result = model.compute({"n_trials": 3, "success_probs": [0.9, 0.8, 0.7], "seed": 1})
    assert result["expected_trials"] > 0


def test_get_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list)
    assert len(eqs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-416"
