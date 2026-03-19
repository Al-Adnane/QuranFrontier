#!/usr/bin/env python3
"""Tests for AlBayyinahBayesianEvidence (QSM-398)."""
import pytest
from science.al_bayyinah_bayesian_evidence.al_bayyinah_bayesian_evidence import AlBayyinahBayesianEvidence


class TestAlBayyinahBayesianEvidence:

    @pytest.fixture
    def model(self):
        return AlBayyinahBayesianEvidence()

    def test_initialization(self, model):
        assert model.model_id == "QSM-398"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Bayes" in s or "likelihood" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"prior": 0.5, "likelihood_ratio": 3.0, "n_pieces": 3})
        for key in ("posterior", "bayes_factor", "evidence_strength", "bayyinah_score"):
            assert key in result

    def test_single_update_correct(self, model):
        result = model.compute({"prior": 0.5, "likelihood_ratio": 3.0, "n_pieces": 1})
        assert abs(result["posterior"] - 0.75) < 0.001

    def test_posterior_increases_with_evidence(self, model):
        r1 = model.compute({"prior": 0.5, "likelihood_ratio": 3.0, "n_pieces": 1})
        r5 = model.compute({"prior": 0.5, "likelihood_ratio": 3.0, "n_pieces": 5})
        assert r5["posterior"] > r1["posterior"]

    def test_posterior_bounded(self, model):
        # Use moderate LR to avoid numerical saturation to 1.0
        result = model.compute({"prior": 0.1, "likelihood_ratio": 2.0, "n_pieces": 5})
        assert 0.0 < result["posterior"] <= 1.0

    def test_bayes_factor_is_lr_power_n(self, model):
        result = model.compute({"prior": 0.5, "likelihood_ratio": 2.0, "n_pieces": 3})
        assert abs(result["bayes_factor"] - 8.0) < 0.01

    def test_evidence_strength_string(self, model):
        result = model.compute({"prior": 0.5, "likelihood_ratio": 100.0, "n_pieces": 2})
        assert isinstance(result["evidence_strength"], str)
        assert result["evidence_strength"] in ["anecdotal", "moderate", "strong", "very strong", "decisive"]

    def test_bayyinah_score_range(self, model):
        result = model.compute({"prior": 0.5, "likelihood_ratio": 5.0, "n_pieces": 3})
        assert 0.0 <= result["bayyinah_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-398"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "98" in model.islamic_source
