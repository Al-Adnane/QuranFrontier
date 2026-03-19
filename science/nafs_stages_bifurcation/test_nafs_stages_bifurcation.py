"""Tests for NafsStageBifurcation — QSM-253."""
import pytest
from science.nafs_stages_bifurcation.nafs_stages_bifurcation import NafsStageBifurcation


@pytest.fixture
def model():
    return NafsStageBifurcation()


def test_initialization(model):
    assert model.model_id == "QSM-253"
    assert model.name == "Nafs Stages Bifurcation"
    assert model.framework is not None


def test_mathematical_structures(model):
    structs = model.get_mathematical_structures()
    assert isinstance(structs, list)
    combined = " ".join(structs).lower()
    assert "bifurcation" in combined or "potential" in combined


def test_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list)
    combined = " ".join(eqs)
    assert "V(x)" in combined


def test_compute_returns_dict(model):
    result = model.compute({})
    assert isinstance(result, dict)


def test_compute_keys(model):
    result = model.compute({})
    for key in ["trajectory", "final_stage", "stage_name", "nafs_score"]:
        assert key in result, f"Missing key: {key}"


def test_positive_mu_evolves_upward(model):
    # mu=2.0, x0=0.5 — positive attractor should drive score above 0.5
    result = model.compute({"spiritual_param": 2.0, "initial_state": 0.5})
    assert result["nafs_score"] > 0.5


def test_stage_name_valid(model):
    result = model.compute({})
    valid_names = set(NafsStageBifurcation.STAGE_NAMES.values())
    assert result["stage_name"] in valid_names


def test_nafs_score_range(model):
    result = model.compute({})
    assert 0.0 <= result["nafs_score"] <= 1.0


def test_verify(model):
    v = model.verify()
    assert "valid" in v
    assert "checks" in v
    assert "model_id" in v
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"
