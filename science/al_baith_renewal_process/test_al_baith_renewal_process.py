"""Tests for AlBaithRenewalProcess (QSM-427)."""
import pytest
from science.al_baith_renewal_process.al_baith_renewal_process import AlBaithRenewalProcess


@pytest.fixture
def model():
    return AlBaithRenewalProcess()


def test_model_id(model):
    assert model.model_id == "QSM-427"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"


def test_renewal_rate_inverse_mean(model):
    result = model.compute({"inter_renewal_times": [2.0, 2.0, 2.0, 2.0]})
    assert abs(result["renewal_rate"] - 0.5) < 1e-9


def test_expected_renewals_consistent(model):
    result = model.compute({"inter_renewal_times": [2.0, 2.0, 2.0, 2.0]})
    assert abs(result["expected_renewals"] - 4.0) < 1e-9


def test_baith_score_range(model):
    result = model.compute({"inter_renewal_times": [1.0, 1.5, 2.0, 0.5]})
    assert 0.0 < result["baith_score"] < 1.0


def test_renewal_function_length(model):
    times = [1.0, 2.0, 3.0, 4.0, 5.0]
    result = model.compute({"inter_renewal_times": times})
    assert len(result["renewal_function"]) == len(times)


def test_get_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list) and len(eqs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-427"
