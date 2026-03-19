"""Tests for AlWasiMeasureTheory (QSM-426)."""
import pytest
from science.al_wasi_measure_theory.al_wasi_measure_theory import AlWasiMeasureTheory


@pytest.fixture
def model():
    return AlWasiMeasureTheory()


def test_model_id(model):
    assert model.model_id == "QSM-426"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"


def test_full_set_measure_one(model):
    result = model.compute({"universe_size": 5, "set_elements": [0, 1, 2, 3, 4]})
    assert abs(result["measure"] - 1.0) < 1e-9


def test_empty_set_measure_zero(model):
    result = model.compute({"universe_size": 5, "set_elements": []})
    assert abs(result["measure"]) < 1e-9


def test_partial_set_measure(model):
    result = model.compute({"universe_size": 10, "set_elements": [0, 1, 2, 3, 4]})
    assert abs(result["measure"] - 0.5) < 1e-9


def test_wasi_score_range(model):
    result = model.compute({"universe_size": 8, "set_elements": [1, 2, 3]})
    assert 0.0 < result["wasi_score"] < 1.0


def test_sigma_algebra_size_power_of_two(model):
    result = model.compute({"universe_size": 4, "set_elements": [0, 1]})
    assert result["sigma_algebra_size"] == 16  # 2^4


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-426"
