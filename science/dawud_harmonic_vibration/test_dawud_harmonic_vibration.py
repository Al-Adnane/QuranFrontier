"""Tests for DawudHarmonicVibration (QSM-421)."""
import pytest
from science.dawud_harmonic_vibration.dawud_harmonic_vibration import DawudHarmonicVibration


@pytest.fixture
def model():
    return DawudHarmonicVibration()


def test_model_id(model):
    assert model.model_id == "QSM-421"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"


def test_single_harmonic_zero_entropy(model):
    result = model.compute({"frequencies": [440.0], "amplitudes": [1.0], "n_harmonics": 1})
    assert abs(result["dawud_score"]) < 1e-9


def test_multiple_harmonics_nonzero_score(model):
    result = model.compute({
        "frequencies": [220.0, 440.0, 660.0],
        "amplitudes": [1.0, 0.5, 0.25],
        "n_harmonics": 3,
    })
    assert result["dawud_score"] > 0


def test_power_sum_consistent(model):
    result = model.compute({
        "frequencies": [100.0, 200.0, 300.0],
        "amplitudes": [2.0, 1.0, 0.5],
        "n_harmonics": 3,
    })
    expected = sum(h["power"] for h in result["harmonics"])
    assert abs(result["total_power"] - expected) < 1e-9


def test_fundamental_freq(model):
    result = model.compute({"frequencies": [330.0, 660.0], "amplitudes": [1.0, 0.5], "n_harmonics": 2})
    assert abs(result["fundamental_freq"] - 330.0) < 1e-9


def test_dawud_score_range(model):
    result = model.compute({"frequencies": [110.0, 220.0, 330.0, 440.0],
                             "amplitudes": [1.0, 0.7, 0.5, 0.3], "n_harmonics": 4})
    assert 0.0 <= result["dawud_score"] < 1.0


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-421"
