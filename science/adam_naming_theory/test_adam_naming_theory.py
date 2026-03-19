"""Tests for AdamNamingTheory (QSM-415)."""
import pytest
from science.adam_naming_theory.adam_naming_theory import AdamNamingTheory


@pytest.fixture
def model():
    return AdamNamingTheory()


def test_model_id(model):
    assert model.model_id == "QSM-415"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"


def test_perfect_bijection(model):
    result = model.compute({"objects": ["sun", "moon", "star"], "names": ["shams", "qamar", "najm"]})
    assert result["is_bijective"] is True
    assert abs(result["adam_score"] - 1.0) < 1e-9
    assert abs(result["coverage"] - 1.0) < 1e-9


def test_partial_coverage(model):
    result = model.compute({"objects": ["a", "b", "c", "d"], "names": ["x", "y"]})
    assert result["coverage"] < 1.0
    assert result["is_bijective"] is False


def test_mapping_keys(model):
    result = model.compute({"objects": [1, 2, 3], "names": ["one", "two", "three"]})
    assert len(result["mapping"]) == 3


def test_duplicate_names_not_bijective(model):
    result = model.compute({"objects": ["a", "b"], "names": ["same", "same"]})
    assert result["is_bijective"] is False
    assert result["adam_score"] < 1.0


def test_get_mathematical_structures(model):
    structures = model.get_mathematical_structures()
    assert isinstance(structures, list)
    assert len(structures) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-415"
    assert all(c["passed"] for c in result["checks"])
