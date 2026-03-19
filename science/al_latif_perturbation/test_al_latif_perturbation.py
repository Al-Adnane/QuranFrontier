"""Tests for AlLatifPerturbation (QSM-425)."""
import pytest
from science.al_latif_perturbation.al_latif_perturbation import AlLatifPerturbation


@pytest.fixture
def model():
    return AlLatifPerturbation()


def test_model_id(model):
    assert model.model_id == "QSM-425"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"


def test_zero_epsilon_no_correction(model):
    result = model.compute({"f_params": [1.0, 2.0, 3.0], "epsilon": 0.0, "x": 2.0})
    assert abs(result["first_order"]) < 1e-12
    assert abs(result["second_order"]) < 1e-12


def test_sensitivity_correct(model):
    result = model.compute({"f_params": [1.0, 0.0, 0.0], "epsilon": 0.1, "x": 3.0})
    assert abs(result["sensitivity"] - 6.0) < 1e-9


def test_latif_score_range(model):
    result = model.compute({"f_params": [1.0, 1.0, 0.0], "epsilon": 0.1, "x": 1.0})
    assert 0.0 < result["latif_score"] < 1.0


def test_zeroth_order_correct(model):
    # f_0(x) = 2*x^2 + 3*x + 1 at x=2: 8 + 6 + 1 = 15
    result = model.compute({"f_params": [2.0, 3.0, 1.0], "epsilon": 0.0, "x": 2.0})
    assert abs(result["zeroth_order"] - 15.0) < 1e-9


def test_get_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list) and len(eqs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-425"
