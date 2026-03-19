"""Tests for HalalHaramTypeTheory — QSM-255."""
import pytest
from science.halal_haram_type_theory.halal_haram_type_theory import HalalHaramTypeTheory


@pytest.fixture
def model():
    return HalalHaramTypeTheory()


def test_initialization(model):
    assert model.model_id == "QSM-255"
    assert model.name == "Halal Haram Type Theory"
    assert model.framework is not None


def test_mathematical_structures(model):
    structs = model.get_mathematical_structures()
    assert isinstance(structs, list)
    combined = " ".join(structs).lower()
    assert "type" in combined or "judgment" in combined


def test_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list)
    combined = " ".join(eqs)
    assert "wajib" in combined or "haram" in combined


def test_compute_returns_dict(model):
    result = model.compute({})
    assert isinstance(result, dict)


def test_compute_keys(model):
    result = model.compute({})
    for key in ["wajib", "mandub", "mubah", "makruh", "haram", "classification_score"]:
        assert key in result, f"Missing key: {key}"


def test_default_classification(model):
    result = model.compute({})
    assert "prayer" in result["wajib"]
    assert "charity" in result["mandub"]
    assert "eating_halal" in result["mubah"]
    assert "music" in result["makruh"]
    assert "alcohol" in result["haram"]


def test_score_range(model):
    result = model.compute({})
    assert 0.0 <= result["classification_score"] <= 1.0


def test_haram_actions_classified(model):
    result = model.compute({"actions": ["alcohol", "gambling"],
                             "category_map": {"alcohol": "haram", "gambling": "haram"}})
    assert result["n_haram"] == 2
    assert result["n_halal"] == 0


def test_verify(model):
    v = model.verify()
    assert "valid" in v
    assert "checks" in v
    assert "model_id" in v
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"
