"""Tests for JihadNafsMinimax module."""
import pytest
from science.jihad_nafs_minimax.jihad_nafs_minimax import JihadNafsMinimax


@pytest.fixture
def model():
    return JihadNafsMinimax()


def test_initialization(model):
    assert model.model_id == "QSM-260"
    assert model.name == "Jihad Nafs Minimax"
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"
    assert "Quran" in model.islamic_source or "Hadith" in model.islamic_source


def test_mathematical_structures(model):
    structures = model.get_mathematical_structures()
    assert isinstance(structures, list)
    combined = " ".join(structures).lower()
    assert "minimax" in combined or "zero-sum" in combined


def test_key_equations(model):
    equations = model.get_key_equations()
    assert isinstance(equations, list)
    combined = " ".join(equations).lower()
    assert "minimax" in combined or "saddle" in combined


def test_compute_returns_dict(model):
    result = model.compute({})
    assert isinstance(result, dict)


def test_compute_keys(model):
    result = model.compute({})
    expected_keys = {"minimax_value", "ego_optimal", "virtue_optimal",
                     "nash_equilibrium", "jihad_score", "has_saddle_point", "maximin_value"}
    assert expected_keys.issubset(result.keys())


def test_minimax_leq_maximin(model):
    result = model.compute({})
    assert result["minimax_value"] <= result["maximin_value"] + 1e-9


def test_jihad_score_range(model):
    result = model.compute({})
    assert 0.0 <= result["jihad_score"] <= 1.0


def test_nash_equilibrium_is_list(model):
    result = model.compute({})
    assert isinstance(result["nash_equilibrium"], list)
    assert len(result["nash_equilibrium"]) == 2


def test_verify(model):
    v = model.verify()
    assert isinstance(v, dict)
    assert "valid" in v
    assert "checks" in v
    assert "model_id" in v
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"
