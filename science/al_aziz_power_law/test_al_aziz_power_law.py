"""Tests for AlAzizPowerLaw (QSM-424)."""
import pytest
from science.al_aziz_power_law.al_aziz_power_law import AlAzizPowerLaw


@pytest.fixture
def model():
    return AlAzizPowerLaw()


def test_model_id(model):
    assert model.model_id == "QSM-424"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"


def test_alpha_greater_than_one(model):
    result = model.compute({"data": [1, 2, 4, 8, 16, 32]})
    assert result["alpha"] > 1.0


def test_ks_stat_range(model):
    result = model.compute({"data": [1.0, 1.5, 2.0, 3.0, 5.0, 8.0]})
    assert 0.0 <= result["ks_statistic"] <= 1.0


def test_aziz_score_range(model):
    result = model.compute({"data": [1, 2, 4, 8, 16]})
    assert 0.0 < result["aziz_score"] < 1.0


def test_xmin_is_minimum(model):
    data = [3.0, 7.0, 1.5, 9.0]
    result = model.compute({"data": data})
    assert abs(result["xmin"] - min(data)) < 1e-9


def test_get_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list) and len(eqs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-424"
