"""Tests for JannahJahannamTopology — QSM-254."""
import pytest
from science.jannah_jahannam_topology.jannah_jahannam_topology import JannahJahannamTopology


@pytest.fixture
def model():
    return JannahJahannamTopology()


def test_initialization(model):
    assert model.model_id == "QSM-254"
    assert model.name == "Jannah Jahannam Topology"
    assert model.framework is not None


def test_mathematical_structures(model):
    structs = model.get_mathematical_structures()
    assert isinstance(structs, list)
    combined = " ".join(structs).lower()
    assert "topolog" in combined


def test_key_equations(model):
    eqs = model.get_key_equations()
    assert isinstance(eqs, list)
    combined = " ".join(eqs)
    assert "Jannah" in combined or "Firdaws" in combined


def test_compute_returns_dict(model):
    result = model.compute({})
    assert isinstance(result, dict)


def test_compute_keys(model):
    result = model.compute({})
    for key in ["jannah_souls", "jahannam_souls", "barzakh_souls",
                "topological_separation", "jannah_score", "n_classified"]:
        assert key in result, f"Missing key: {key}"


def test_positive_souls_jannah(model):
    result = model.compute({"souls": [0.5, 0.8, 0.3]})
    assert result["jannah_souls"] == 3
    assert result["jahannam_souls"] == 0


def test_negative_souls_jahannam(model):
    result = model.compute({"souls": [-0.5, -0.8]})
    assert result["jahannam_souls"] == 2
    assert result["jannah_souls"] == 0


def test_jannah_score_range(model):
    result = model.compute({})
    assert 0.0 <= result["jannah_score"] <= 1.0


def test_verify(model):
    v = model.verify()
    assert "valid" in v
    assert "checks" in v
    assert "model_id" in v
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"
