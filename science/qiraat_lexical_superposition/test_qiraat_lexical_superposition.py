#!/usr/bin/env python3
"""Tests for QiraatLexicalSuperposition (QSM-711)."""
import pytest
from science.qiraat_lexical_superposition.qiraat_lexical_superposition import (
    QiraatLexicalSuperposition,
)


class TestQiraatLexicalSuperposition:

    @pytest.fixture
    def model(self):
        return QiraatLexicalSuperposition()

    def test_initialization(self, model):
        assert model.model_id == "QSM-711"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "الكهف" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("superposition" in s.lower() or "psi" in s or "Born" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({
            "word": "nasa",
            "meanings": ["forget", "postpone"],
            "qiraa_tradition": "hafs",
            "prior_probs": [0.6, 0.4],
        })
        for key in ("collapsed_meaning", "superposition_entropy", "collapse_probability", "coherence"):
            assert key in result

    def test_uniform_priors_max_entropy(self, model):
        result = model.compute({
            "meanings": ["A", "B"],
            "prior_probs": [0.5, 0.5],
        })
        assert result["superposition_entropy"] > 0.0

    def test_peaked_prior_collapses_correctly(self, model):
        result = model.compute({
            "meanings": ["forget", "postpone"],
            "prior_probs": [0.9, 0.1],
        })
        assert result["collapsed_meaning"] == "forget"

    def test_peaked_lower_entropy(self, model):
        r_uniform = model.compute({"meanings": ["A", "B"], "prior_probs": [0.5, 0.5]})
        r_peaked = model.compute({"meanings": ["A", "B"], "prior_probs": [0.9, 0.1]})
        assert r_peaked["superposition_entropy"] < r_uniform["superposition_entropy"]

    def test_coherence_equals_max_prob(self, model):
        result = model.compute({
            "meanings": ["forget", "postpone"],
            "prior_probs": [0.9, 0.1],
        })
        assert abs(result["coherence"] - 0.9) < 1e-6

    def test_collapse_probability_bounded(self, model):
        result = model.compute({
            "meanings": ["A", "B", "C"],
            "prior_probs": [0.5, 0.3, 0.2],
        })
        assert 0.0 <= result["collapse_probability"] <= 1.0

    def test_entropy_nonneg(self, model):
        result = model.compute({"meanings": ["A", "B"], "prior_probs": [0.7, 0.3]})
        assert result["superposition_entropy"] >= 0.0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert "collapsed_meaning" in result

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
