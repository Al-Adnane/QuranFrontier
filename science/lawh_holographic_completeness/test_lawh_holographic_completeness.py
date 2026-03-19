"""Tests for LawhHolographicCompleteness (QSM-504)."""
import math
import pytest
from science.lawh_holographic_completeness.lawh_holographic_completeness import LawhHolographicCompleteness


@pytest.fixture
def model():
    return LawhHolographicCompleteness()


def test_default_compute_returns_expected_keys(model):
    result = model.compute({})
    assert "bekenstein_bound" in result
    assert "compression_ratio" in result
    assert "holographic_efficiency" in result
    assert "lawh_score" in result


def test_bekenstein_bound_positive(model):
    """Bekenstein bound must be strictly positive."""
    for area in [1.0, 10.0, 100.0]:
        result = model.compute({"entropy_values": [1.0, 2.0], "boundary_area": area})
        assert result["bekenstein_bound"] > 0.0


def test_holographic_efficiency_in_unit_interval(model):
    """Holographic efficiency must lie in [0, 1]."""
    for entropy in [[0.1], [1.0, 2.0, 3.0], [100.0, 200.0]]:
        result = model.compute({"entropy_values": entropy, "boundary_area": 10.0})
        assert 0.0 <= result["holographic_efficiency"] <= 1.0


def test_lawh_score_in_unit_interval(model):
    """Lawh score must lie in [0, 1)."""
    for entropy in [[0.01], [1.0, 2.0, 3.0], [50.0, 50.0]]:
        result = model.compute({"entropy_values": entropy, "boundary_area": 10.0})
        assert 0.0 <= result["lawh_score"] < 1.0


def test_bekenstein_bound_scales_with_area(model):
    """Larger boundary area → larger Bekenstein bound."""
    r_small = model.compute({"entropy_values": [1.0], "boundary_area": 5.0})
    r_large = model.compute({"entropy_values": [1.0], "boundary_area": 20.0})
    assert r_large["bekenstein_bound"] > r_small["bekenstein_bound"]


def test_bekenstein_bound_formula(model):
    """Verify I_max = A / (4 * ln 2)."""
    area = 10.0
    result = model.compute({"entropy_values": [1.0], "boundary_area": area})
    expected = area / (4.0 * math.log(2.0))
    assert abs(result["bekenstein_bound"] - expected) < 1e-10


def test_high_entropy_gives_efficiency_one(model):
    """When total entropy >> Bekenstein bound, efficiency clamps to 1."""
    result = model.compute({"entropy_values": [1000.0, 1000.0], "boundary_area": 1.0})
    assert result["holographic_efficiency"] == 1.0


def test_low_entropy_gives_efficiency_below_one(model):
    """When total entropy << Bekenstein bound, efficiency < 1."""
    result = model.compute({"entropy_values": [0.001], "boundary_area": 100.0})
    assert result["holographic_efficiency"] < 1.0


def test_compression_ratio_positive(model):
    result = model.compute({"entropy_values": [1.0, 2.0, 3.0], "boundary_area": 10.0})
    assert result["compression_ratio"] > 0.0


def test_verify_passes(model):
    v = model.verify()
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"


def test_model_id(model):
    assert model.model_id == "QSM-504"


def test_islamic_source_contains_quran(model):
    assert "Quran" in model.islamic_source
