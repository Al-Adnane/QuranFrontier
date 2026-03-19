#!/usr/bin/env python3
"""Tests for TalGerminationStochastic (QSM-576)."""
import pytest
from science.tal_germination_stochastic.tal_germination_stochastic import TalGerminationStochastic


class TestTalGerminationStochastic:

    @pytest.fixture
    def model(self):
        return TalGerminationStochastic()

    def test_initialization(self, model):
        assert model.model_id == "QSM-576"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("PGF" in s or "pgf" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("mean_population", "extinction_prob", "is_supercritical", "quran_ratio"):
            assert key in result

    def test_mean_population_formula(self, model):
        result = model.compute({"mu": 3.0, "n_generations": 2})
        assert abs(result["mean_population"] - 9.0) < 1e-9

    def test_supercritical_flag(self, model):
        result = model.compute({"mu": 2.0})
        assert result["is_supercritical"] is True

    def test_subcritical_flag(self, model):
        result = model.compute({"mu": 0.5})
        assert result["is_supercritical"] is False

    def test_extinction_subcritical(self, model):
        result = model.compute({"mu": 0.5})
        assert result["extinction_prob"] >= 1.0

    def test_extinction_supercritical_less_than_one(self, model):
        result = model.compute({"mu": 5.0})
        assert result["extinction_prob"] < 1.0

    def test_quran_ratio(self, model):
        result = model.compute({})
        assert result["quran_ratio"] == 700.0

    def test_larger_mu_larger_population(self, model):
        r1 = model.compute({"mu": 2.0, "n_generations": 4})
        r2 = model.compute({"mu": 3.0, "n_generations": 4})
        assert r2["mean_population"] > r1["mean_population"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
