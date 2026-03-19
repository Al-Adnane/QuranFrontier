"""Tests for AyyubExtremeValuePatience (QSM-419)."""
import pytest
from science.ayyub_extreme_value_patience.ayyub_extreme_value_patience import AyyubExtremeValuePatience


@pytest.fixture
def model():
    return AyyubExtremeValuePatience()


def test_model_id(model):
    assert model.model_id == "QSM-419"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"


def test_survival_prob_range(model):
    result = model.compute({"adversity_levels": [1.0, 2.0, 3.0, 4.0, 5.0]})
    assert 0.0 <= result["survival_prob"] <= 1.0


def test_weibull_k_positive(model):
    result = model.compute({"adversity_levels": [1.0, 2.0, 3.0]})
    assert result["weibull_k"] > 0


def test_weibull_lambda_positive(model):
    result = model.compute({"adversity_levels": [2.0, 4.0, 6.0]})
    assert result["weibull_lambda"] > 0


def test_survival_at_threshold(model):
    # Survival must decrease as threshold increases (for fixed distribution)
    r_low_thresh = model.compute({"adversity_levels": [1.0, 2.0, 3.0, 4.0, 5.0], "threshold": 1.0})
    r_high_thresh = model.compute({"adversity_levels": [1.0, 2.0, 3.0, 4.0, 5.0], "threshold": 10.0})
    assert r_high_thresh["survival_prob"] <= r_low_thresh["survival_prob"]


def test_get_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list) and len(eqs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-419"
