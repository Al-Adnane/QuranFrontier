#!/usr/bin/env python3
"""Tests for AlImranLineageBranching (QSM-303)."""
import pytest
from science.al_imran_lineage_branching.al_imran_lineage_branching import AlImranLineageBranching


class TestAlImranLineageBranching:

    @pytest.fixture
    def model(self):
        return AlImranLineageBranching()

    def test_initialization(self, model):
        assert model.model_id == "QSM-303"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("pgf" in s.lower() or "G(s)" in s or "generat" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"generations": 5, "offspring_probs": [0.2, 0.4, 0.4]})
        for key in ("extinction_prob", "mean_offspring", "expected_size_gen_n", "lineage_score"):
            assert key in result

    def test_subcritical_extinction_certain(self, model):
        result = model.compute({"offspring_probs": [0.8, 0.2]})
        assert result["extinction_prob"] == 1.0

    def test_supercritical_extinction_less_than_one(self, model):
        result = model.compute({"offspring_probs": [0.05, 0.05, 0.9]})
        assert result["extinction_prob"] < 1.0

    def test_mean_offspring_correct(self, model):
        result = model.compute({"offspring_probs": [0.0, 1.0]})
        assert abs(result["mean_offspring"] - 1.0) < 1e-9

    def test_lineage_score_range(self, model):
        result = model.compute({"offspring_probs": [0.1, 0.3, 0.6]})
        assert 0.0 <= result["lineage_score"] <= 1.0

    def test_expected_size_generation_zero(self, model):
        result = model.compute({"generations": 0, "offspring_probs": [0.2, 0.8]})
        assert abs(result["expected_size_gen_n"] - 1.0) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-303"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_normalisation(self, model):
        result = model.compute({"offspring_probs": [2, 4, 4]})
        assert 0.0 <= result["extinction_prob"] <= 1.0

    def test_extinction_prob_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["extinction_prob"] <= 1.0
