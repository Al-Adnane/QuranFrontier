"""Tests for YunusAbsorptionChain (QSM-420)."""
import pytest
from science.yunus_absorption_chain.yunus_absorption_chain import YunusAbsorptionChain


@pytest.fixture
def model():
    return YunusAbsorptionChain()


DEFAULT_INPUTS = {
    "states": ["dark", "cry", "rescued"],
    "transition_matrix": [[0.5, 0.4, 0.1], [0.0, 0.3, 0.7], [0.0, 0.0, 1.0]],
    "initial_state": 0,
}


def test_model_id(model):
    assert model.model_id == "QSM-420"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"


def test_absorption_probs_range(model):
    result = model.compute(DEFAULT_INPUTS)
    for p in result["absorption_probs"]:
        assert 0.0 <= p <= 1.0 + 1e-9


def test_absorbing_state_zero_time(model):
    result = model.compute(DEFAULT_INPUTS)
    assert abs(result["mean_absorption_times"][-1]) < 1e-9


def test_yunus_score_range(model):
    result = model.compute(DEFAULT_INPUTS)
    assert 0.0 < result["yunus_score"] <= 1.0


def test_transient_states_positive_time(model):
    result = model.compute(DEFAULT_INPUTS)
    assert result["mean_absorption_times"][0] > 0


def test_get_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list) and len(eqs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-420"
