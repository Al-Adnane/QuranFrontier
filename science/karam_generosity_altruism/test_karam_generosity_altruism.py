#!/usr/bin/env python3
"""Tests for KaramGenerosityAltruism (QSM-439)."""
import pytest
from science.karam_generosity_altruism.karam_generosity_altruism import KaramGenerosityAltruism


class TestKaramGenerosityAltruism:

    @pytest.fixture
    def model(self):
        return KaramGenerosityAltruism()

    def test_initialization(self, model):
        assert model.model_id == "QSM-439"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("700" in s or "generosity" in s.lower() or "W" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"initial_gift": 1.0, "multiplication_factor": 700.0, "n_rounds": 1})
        for key in ("final_wealth", "total_return", "social_welfare", "karam_score"):
            assert key in result

    def test_quranic_multiplication(self, model):
        result = model.compute({"initial_gift": 1.0, "multiplication_factor": 700.0, "n_rounds": 1})
        assert abs(result["final_wealth"] - 700.0) < 1e-6

    def test_compounding(self, model):
        r1 = model.compute({"initial_gift": 1.0, "multiplication_factor": 2.0, "n_rounds": 2})
        r2 = model.compute({"initial_gift": 1.0, "multiplication_factor": 2.0, "n_rounds": 3})
        assert r2["final_wealth"] > r1["final_wealth"]

    def test_karam_score_range(self, model):
        result = model.compute({"initial_gift": 1.0, "multiplication_factor": 700.0, "n_rounds": 1})
        assert 0.0 <= result["karam_score"] <= 1.0

    def test_zero_rounds(self, model):
        result = model.compute({"initial_gift": 5.0, "multiplication_factor": 700.0, "n_rounds": 0})
        assert abs(result["final_wealth"] - 5.0) < 1e-6

    def test_social_welfare_positive(self, model):
        result = model.compute({"initial_gift": 1.0, "n_rounds": 1})
        assert result["social_welfare"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-439"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
