"""Tests for SulaymanMultiagentJinn (QSM-418)."""
import pytest
from science.sulayman_multiagent_jinn.sulayman_multiagent_jinn import SulaymanMultiagentJinn


@pytest.fixture
def model():
    return SulaymanMultiagentJinn()


def test_model_id(model):
    assert model.model_id == "QSM-418"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"


def test_more_agents_more_throughput(model):
    r1 = model.compute({"n_jinn": 1, "n_humans": 1, "n_birds": 1, "seed": 0})
    r2 = model.compute({"n_jinn": 5, "n_humans": 5, "n_birds": 5, "seed": 0})
    assert r2["throughput"] > r1["throughput"]


def test_sulayman_score_range(model):
    result = model.compute({"n_jinn": 2, "n_humans": 2, "n_birds": 2, "seed": 1})
    assert 0.0 < result["sulayman_score"] < 1.0


def test_assignment_keys(model):
    result = model.compute({"n_jinn": 3, "n_humans": 2, "n_birds": 1, "seed": 7})
    assert set(result["assignments"].keys()) == {"jinn", "human", "bird"}


def test_coordination_efficiency_positive(model):
    result = model.compute({"n_jinn": 2, "n_humans": 2, "n_birds": 2, "task_complexity": 0.8, "seed": 3})
    assert result["coordination_efficiency"] > 0


def test_get_mathematical_structures(model):
    structs = model.get_mathematical_structures()
    assert isinstance(structs, list) and len(structs) >= 3


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-418"
