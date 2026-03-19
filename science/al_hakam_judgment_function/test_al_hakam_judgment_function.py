#!/usr/bin/env python3
"""Tests for AlHakamJudgmentFunction (QSM-594)."""
import pytest
from science.al_hakam_judgment_function.al_hakam_judgment_function import AlHakamJudgmentFunction


class TestAlHakamJudgmentFunction:

    @pytest.fixture
    def model(self):
        return AlHakamJudgmentFunction()

    def test_initialization(self, model):
        assert model.model_id == "QSM-594"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"posteriors": [0.2, 0.7, 0.1], "true_label": 1})
        for key in ("predicted_class", "max_posterior", "bayes_risk_bound", "is_correct"):
            assert key in result

    def test_correct_argmax(self, model):
        result = model.compute({"posteriors": [0.1, 0.8, 0.1], "true_label": 1})
        assert result["predicted_class"] == 1
        assert result["is_correct"] is True

    def test_posteriors_normalised(self, model):
        result = model.compute({"posteriors": [1.0, 2.0, 1.0]})
        assert abs(sum(result["posteriors_norm"]) - 1.0) < 1e-10

    def test_bayes_risk_range(self, model):
        result = model.compute({"posteriors": [0.3, 0.5, 0.2]})
        assert 0.0 <= result["bayes_risk_bound"] <= 1.0

    def test_max_posterior_correct(self, model):
        result = model.compute({"posteriors": [0.1, 0.8, 0.1]})
        assert abs(result["max_posterior"] - 0.8) < 1e-10

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
