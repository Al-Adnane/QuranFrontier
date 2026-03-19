"""Tests for AlMuhsiCountingTheory (QSM-429)."""
import pytest
from science.al_muhsi_counting_theory.al_muhsi_counting_theory import AlMuhsiCountingTheory


@pytest.fixture
def model():
    return AlMuhsiCountingTheory()


def test_model_id(model):
    assert model.model_id == "QSM-429"


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"


def test_combinations_5_2(model):
    result = model.compute({"n": 5, "k": 2})
    assert result["combinations"] == 10


def test_permutations_5_2(model):
    result = model.compute({"n": 5, "k": 2})
    assert result["permutations"] == 20


def test_stirling_4_2(model):
    result = model.compute({"n": 4, "k": 2})
    assert result["stirling_second"] == 7


def test_combinations_n_k_zero(model):
    result = model.compute({"n": 7, "k": 0})
    assert result["combinations"] == 1


def test_muhsi_score_range(model):
    result = model.compute({"n": 10, "k": 4})
    assert 0.0 < result["muhsi_score"] < 1.0


def test_verify(model):
    result = model.verify()
    assert result["valid"] is True
    assert result["model_id"] == "QSM-429"
