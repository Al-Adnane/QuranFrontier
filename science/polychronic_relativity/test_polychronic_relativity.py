"""Tests for PolychronicRelativity (QSM-502)."""
import math
import pytest
from science.polychronic_relativity.polychronic_relativity import PolychronicRelativity


@pytest.fixture
def model():
    return PolychronicRelativity()


def test_default_compute_returns_expected_keys(model):
    result = model.compute({})
    assert "proper_time" in result
    assert "time_scale" in result
    assert "ratio_constant" in result
    assert "bimetric_gap" in result


def test_ratio_constant_always_50(model):
    """ratio_constant must be exactly 50 regardless of inputs."""
    for t in [0.001, 1.0, 1000.0]:
        for obs in ["material", "angelic"]:
            for phi in [0.0, 0.5, 2.0]:
                result = model.compute({
                    "coordinate_time": t,
                    "observer_class": obs,
                    "gravitational_potential": phi,
                })
                assert result["ratio_constant"] == 50.0


def test_angelic_proper_time_less_than_material(model):
    """Angelic proper time must be strictly less than material proper time."""
    r_mat = model.compute({"coordinate_time": 1.0, "observer_class": "material"})
    r_ang = model.compute({"coordinate_time": 1.0, "observer_class": "angelic"})
    assert r_ang["proper_time"] < r_mat["proper_time"]


def test_same_gravitational_field_correct_scaling(model):
    """In flat space, material proper time / angelic proper time == 50."""
    r_mat = model.compute({"coordinate_time": 1.0, "observer_class": "material", "gravitational_potential": 0.0})
    r_ang = model.compute({"coordinate_time": 1.0, "observer_class": "angelic", "gravitational_potential": 0.0})
    ratio = r_mat["proper_time"] / r_ang["proper_time"]
    assert abs(ratio - 50.0) < 1e-10


def test_gravitational_potential_reduces_proper_time(model):
    """Higher gravitational potential slows proper time for both observers."""
    r0 = model.compute({"coordinate_time": 1.0, "observer_class": "material", "gravitational_potential": 0.0})
    r1 = model.compute({"coordinate_time": 1.0, "observer_class": "material", "gravitational_potential": 1.0})
    assert r1["proper_time"] < r0["proper_time"]


def test_bimetric_gap_positive(model):
    """The gap between two metrics must be strictly positive."""
    result = model.compute({})
    assert result["bimetric_gap"] > 0.0


def test_bimetric_gap_scales_with_gravitational_potential(model):
    """The bimetric gap changes with gravitational potential."""
    r0 = model.compute({"gravitational_potential": 0.0})
    r1 = model.compute({"gravitational_potential": 1.0})
    # Both gaps should be positive; the one in stronger field smaller
    assert r0["bimetric_gap"] > r1["bimetric_gap"]


def test_proper_time_scales_linearly_with_coordinate_time(model):
    r1 = model.compute({"coordinate_time": 1.0, "observer_class": "material"})
    r2 = model.compute({"coordinate_time": 2.0, "observer_class": "material"})
    assert abs(r2["proper_time"] - 2.0 * r1["proper_time"]) < 1e-12


def test_verify_passes(model):
    v = model.verify()
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"


def test_model_id(model):
    assert model.model_id == "QSM-502"


def test_islamic_source_contains_quran(model):
    assert "Quran" in model.islamic_source
