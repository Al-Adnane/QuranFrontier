#!/usr/bin/env python3
"""Tests for QalbBayesianPredictor (QSM-517)."""
import math
import pytest
from science.qalb_bayesian_predictor.qalb_bayesian_predictor import QalbBayesianPredictor


class TestQalbBayesianPredictor:

    @pytest.fixture
    def model(self):
        return QalbBayesianPredictor()

    @pytest.fixture
    def default_inputs(self):
        return {
            "prior": 0.5,
            "likelihoods": [0.8, 0.6, 0.9, 0.3],
            "observations": [1, 1, 0, 1],
        }

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-517"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "22:46" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Bayes" in s or "posterior" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("P(" in e for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("posterior", "surprises", "total_surprise",
                    "free_energy", "hardened_heart_index", "peace_index"):
            assert key in result

    def test_posterior_in_range(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert 0.0 < result["posterior"] < 1.0

    def test_peace_index_in_range(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert 0 < result["peace_index"] <= 1.0

    def test_surprises_nonneg(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert all(s >= 0 for s in result["surprises"])

    def test_total_surprise_sum(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert abs(result["total_surprise"] - sum(result["surprises"])) < 1e-10

    def test_strong_evidence_shifts_posterior(self, model):
        r_weak = model.compute({"prior": 0.5, "likelihoods": [0.6], "observations": [1]})
        r_strong = model.compute({"prior": 0.5, "likelihoods": [0.99], "observations": [1]})
        assert r_strong["posterior"] > r_weak["posterior"]

    def test_hardened_heart_prior_dominates(self, model):
        # Very strong prior + weak counter-evidence: posterior stays near prior
        result = model.compute({"prior": 0.999, "likelihoods": [0.1], "observations": [0]})
        assert result["posterior"] > 0.5

    def test_hardened_heart_index_positive(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["hardened_heart_index"] > 0

    def test_empty_observations(self, model):
        result = model.compute({"prior": 0.5, "likelihoods": [], "observations": []})
        assert isinstance(result, dict)
        assert result["posterior"] >= 0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "posterior" in result

    # verify()
    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-517"
