"""Tests for QalbFieldTheory (QSM-505)."""
import math
import pytest
from research.science.unclassified.qalb_field_theory.qalb_field_theory import QalbFieldTheory


@pytest.fixture
def model():
    return QalbFieldTheory()


def test_default_compute_returns_expected_keys(model):
    result = model.compute({})
    assert "toroidal_frequency" in result
    assert "topological_charge" in result
    assert "soliton_stability" in result
    assert "field_coherence" in result
    assert "qalb_score" in result


def test_toroidal_frequency_positive(model):
    """Angular frequency ω must be strictly positive."""
    for freqs in [[1.0, 2.0, 3.0], [0.5], [10.0, 5.0]]:
        result = model.compute({"em_frequencies": freqs, "coupling_strength": 0.5})
        assert result["toroidal_frequency"] > 0.0


def test_topological_charge_at_least_one(model):
    """Hopf invariant must be >= 1 (non-trivial topology)."""
    for freqs in [[1.0, 2.0, 3.0], [2.0, 1.0], [5.0, 5.0, 5.0]]:
        result = model.compute({"em_frequencies": freqs, "coupling_strength": 0.5})
        assert result["topological_charge"] >= 1


def test_soliton_stability_in_unit_interval(model):
    """Soliton stability must lie in (0, 1]."""
    for freqs in [[1.0, 2.0, 3.0], [1.0, 1.0, 1.0], [1.0, 100.0]]:
        result = model.compute({"em_frequencies": freqs, "coupling_strength": 0.5})
        assert 0.0 < result["soliton_stability"] <= 1.0


def test_qalb_score_in_unit_interval(model):
    """Qalb score must lie in [0, 1)."""
    for freqs in [[1.0, 2.0, 3.0], [1.0], [2.0, 4.0, 6.0]]:
        result = model.compute({"em_frequencies": freqs, "coupling_strength": 0.5})
        assert 0.0 <= result["qalb_score"] < 1.0


def test_identical_frequencies_give_max_stability(model):
    """When all frequencies are equal, deviation is 0 and stability is maximised."""
    result = model.compute({"em_frequencies": [2.0, 2.0, 2.0], "coupling_strength": 0.5})
    assert abs(result["soliton_stability"] - 1.0) < 1e-10


def test_toroidal_frequency_formula(model):
    """ω = 2π f₀ where f₀ = em_frequencies[0]."""
    freqs = [3.0, 1.0, 2.0]
    result = model.compute({"em_frequencies": freqs, "coupling_strength": 0.5})
    expected = 2.0 * math.pi * freqs[0]
    assert abs(result["toroidal_frequency"] - expected) < 1e-10


def test_coupling_strength_zero_gives_zero_coherence(model):
    """With coupling_strength → 0, tanh(g) → 0, so field_coherence → 0."""
    result = model.compute({"em_frequencies": [1.0, 2.0], "coupling_strength": 1e-10})
    assert result["field_coherence"] < 1e-9


def test_topological_charge_integer_type(model):
    result = model.compute({"em_frequencies": [1.0, 2.0, 3.0], "coupling_strength": 0.5})
    assert isinstance(result["topological_charge"], int)


def test_verify_passes(model):
    v = model.verify()
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"


def test_model_id(model):
    assert model.model_id == "QSM-505"


def test_islamic_source_contains_quran(model):
    assert "Quran" in model.islamic_source
