"""Tests for HayyQayyumFixedPoint module."""
import pytest
from science.hayy_qayyum_fixed_point.hayy_qayyum_fixed_point import HayyQayyumFixedPoint


@pytest.fixture
def model():
    return HayyQayyumFixedPoint()


def test_initialization(model):
    assert model.model_id == "QSM-259"
    assert model.name == "Hayy Qayyum Fixed Point"
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"
    assert "Quran" in model.islamic_source


def test_mathematical_structures(model):
    structures = model.get_mathematical_structures()
    assert isinstance(structures, list)
    combined = " ".join(structures)
    assert "Banach" in combined or "contraction" in combined.lower()


def test_key_equations(model):
    equations = model.get_key_equations()
    assert isinstance(equations, list)
    combined = " ".join(equations)
    assert "fixed point" in combined.lower() or "x*" in combined


def test_compute_returns_dict(model):
    result = model.compute({})
    assert isinstance(result, dict)


def test_compute_keys(model):
    result = model.compute({})
    expected_keys = {"fixed_point", "convergence_rate", "is_contraction",
                     "lipschitz_constant", "hayy_qayyum_score", "n_iterations"}
    assert expected_keys.issubset(result.keys())


def test_contraction_detected(model):
    result = model.compute({"mapping_func_coeffs": [0.5, 0.1]})
    assert result["is_contraction"] is True


def test_fixed_point_correct(model):
    result = model.compute({"mapping_func_coeffs": [0.5, 0.1]})
    assert abs(result["fixed_point"] - 0.2) < 0.01


def test_non_contraction(model):
    result = model.compute({"mapping_func_coeffs": [1.5, 0.0]})
    assert result["is_contraction"] is False


def test_verify(model):
    v = model.verify()
    assert isinstance(v, dict)
    assert "valid" in v
    assert "checks" in v
    assert "model_id" in v
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"
