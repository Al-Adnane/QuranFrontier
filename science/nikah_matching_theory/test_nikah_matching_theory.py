"""Tests for NikahMatchingTheory module."""
import pytest
from science.nikah_matching_theory.nikah_matching_theory import NikahMatchingTheory


@pytest.fixture
def model():
    return NikahMatchingTheory()


def test_initialization(model):
    assert model.model_id == "QSM-256"
    assert model.name == "Nikah Matching Theory"
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"
    assert "Quran" in model.islamic_source


def test_mathematical_structures(model):
    structures = model.get_mathematical_structures()
    assert isinstance(structures, list)
    assert len(structures) > 0
    combined = " ".join(structures).lower()
    assert "stable" in combined or "gale" in combined.lower()


def test_key_equations(model):
    equations = model.get_key_equations()
    assert isinstance(equations, list)
    combined = " ".join(equations)
    assert "blocking" in combined.lower()


def test_compute_returns_dict(model):
    result = model.compute({})
    assert isinstance(result, dict)


def test_compute_keys(model):
    result = model.compute({})
    expected_keys = {"matching", "is_stable", "n_blocking_pairs", "social_welfare", "nikah_score", "n_couples"}
    assert expected_keys.issubset(result.keys())


def test_stable_matching(model):
    result = model.compute({})
    assert result["is_stable"] is True


def test_no_blocking_pairs(model):
    result = model.compute({})
    assert result["n_blocking_pairs"] == 0


def test_social_welfare_range(model):
    result = model.compute({})
    assert 0.0 <= result["social_welfare"] <= 1.0


def test_verify(model):
    v = model.verify()
    assert isinstance(v, dict)
    assert "valid" in v
    assert "checks" in v
    assert "model_id" in v
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"
