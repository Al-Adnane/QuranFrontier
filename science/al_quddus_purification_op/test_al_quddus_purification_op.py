"""Tests for AlQuddusPurificationOp (QSM-423)."""
import pytest
from science.al_quddus_purification_op.al_quddus_purification_op import AlQuddusPurificationOp


@pytest.fixture
def model():
    return AlQuddusPurificationOp()


def test_model_id(model):
    assert model.model_id == "QSM-423"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"


def test_full_space_purity_one(model):
    result = model.compute({
        "vector": [1.0, 2.0, 3.0],
        "subspace_basis": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
    })
    assert abs(result["purity"] - 1.0) < 1e-6


def test_orthogonal_vector_zero_purity(model):
    result = model.compute({
        "vector": [0.0, 0.0, 1.0],
        "subspace_basis": [[1.0, 0.0, 0.0]],
    })
    assert result["purity"] < 1e-6


def test_projection_plus_residual(model):
    v = [3.0, 4.0, 0.0]
    result = model.compute({"vector": v, "subspace_basis": [[1.0, 0.0, 0.0]]})
    recon = [result["projected"][i] + result["residual"][i] for i in range(3)]
    for i in range(3):
        assert abs(recon[i] - v[i]) < 1e-9


def test_purity_range(model):
    result = model.compute({
        "vector": [1.0, 1.0, 1.0],
        "subspace_basis": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
    })
    assert 0.0 <= result["purity"] <= 1.0 + 1e-9


def test_get_mathematical_structures(model):
    structs = model.get_mathematical_structures()
    assert isinstance(structs, list) and len(structs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-423"
