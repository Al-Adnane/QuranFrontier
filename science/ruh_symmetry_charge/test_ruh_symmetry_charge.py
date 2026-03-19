"""Tests for RuhSymmetryCharge (QSM-503)."""
import math
import pytest
from science.ruh_symmetry_charge.ruh_symmetry_charge import RuhSymmetryCharge


@pytest.fixture
def model():
    return RuhSymmetryCharge()


def test_default_compute_returns_expected_keys(model):
    result = model.compute({})
    assert "ruh_charge" in result
    assert "phi_integration" in result
    assert "ruh_score" in result
    assert "conservation_ratio" in result


def test_ruh_charge_positive(model):
    """Ruh charge must be strictly positive for nonzero flows."""
    result = model.compute({"information_flows": [1.0, 0.8, 0.6, 0.4], "coupling_constant": 0.1})
    assert result["ruh_charge"] > 0.0


def test_ruh_score_in_unit_interval(model):
    """Ruh score must be in [0, 1)."""
    for flows in [[1.0, 0.8, 0.6, 0.4], [0.1], [5.0, 10.0, 2.0]]:
        result = model.compute({"information_flows": flows, "coupling_constant": 0.1})
        assert 0.0 <= result["ruh_score"] < 1.0


def test_phi_integration_monotone_in_flows(model):
    """More / larger flows → higher Phi."""
    r_small = model.compute({"information_flows": [0.1], "coupling_constant": 0.1})
    r_large = model.compute({"information_flows": [1.0, 2.0, 3.0], "coupling_constant": 0.1})
    assert r_large["phi_integration"] > r_small["phi_integration"]


def test_conservation_ratio_is_one(model):
    """conservation_ratio must always be exactly 1.0."""
    for flows in [[0.5, 0.5], [1.0, 2.0, 3.0], [10.0]]:
        result = model.compute({"information_flows": flows, "coupling_constant": 0.2})
        assert result["conservation_ratio"] == 1.0


def test_ruh_charge_scales_with_coupling(model):
    """Doubling coupling constant should double ruh_charge."""
    r1 = model.compute({"information_flows": [1.0, 1.0], "coupling_constant": 0.1})
    r2 = model.compute({"information_flows": [1.0, 1.0], "coupling_constant": 0.2})
    assert abs(r2["ruh_charge"] - 2.0 * r1["ruh_charge"]) < 1e-12


def test_ruh_charge_scales_with_flows(model):
    """Doubling all flows should double ruh_charge."""
    r1 = model.compute({"information_flows": [1.0, 2.0], "coupling_constant": 0.1})
    r2 = model.compute({"information_flows": [2.0, 4.0], "coupling_constant": 0.1})
    assert abs(r2["ruh_charge"] - 2.0 * r1["ruh_charge"]) < 1e-12


def test_phi_positive_for_nonzero_flows(model):
    result = model.compute({"information_flows": [1.0, 0.5], "coupling_constant": 0.1})
    assert result["phi_integration"] > 0.0


def test_verify_passes(model):
    v = model.verify()
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"


def test_model_id(model):
    assert model.model_id == "QSM-503"


def test_islamic_source_contains_quran(model):
    assert "Quran" in model.islamic_source
