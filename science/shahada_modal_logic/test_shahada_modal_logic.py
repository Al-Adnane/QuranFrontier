"""Tests for ShahadaModalLogic — QSM-251."""
import pytest
from science.shahada_modal_logic.shahada_modal_logic import ShahadaModalLogic


@pytest.fixture
def model():
    return ShahadaModalLogic()


def test_initialization(model):
    assert model.model_id == "QSM-251"
    assert model.name == "Shahada Modal Logic"
    assert model.framework is not None


def test_mathematical_structures(model):
    structs = model.get_mathematical_structures()
    assert isinstance(structs, list)
    assert len(structs) > 0
    combined = " ".join(structs)
    assert "Kripke" in combined


def test_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list)
    assert len(eqs) > 0
    combined = " ".join(eqs)
    assert "\u25a1" in combined  # □ necessity operator


def test_compute_returns_dict(model):
    result = model.compute({})
    assert isinstance(result, dict)


def test_compute_keys(model):
    result = model.compute({})
    for key in ["is_valid", "necessity_score", "possibility_score", "modal_depth", "shahada_score"]:
        assert key in result, f"Missing key: {key}"


def test_necessity_range(model):
    result = model.compute({})
    assert 0.0 <= result["necessity_score"] <= 1.0


def test_shahada_score_positive(model):
    result = model.compute({})
    assert result["shahada_score"] >= 0.0


def test_full_accessibility_is_valid(model):
    # All worlds access all, all proposition values True → necessity_score = 1.0 → is_valid = True
    result = model.compute({"world_count": 4, "proposition_truth": [True, True, True, True]})
    assert result["is_valid"] is True


def test_verify(model):
    v = model.verify()
    assert "valid" in v
    assert "checks" in v
    assert "model_id" in v
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"
