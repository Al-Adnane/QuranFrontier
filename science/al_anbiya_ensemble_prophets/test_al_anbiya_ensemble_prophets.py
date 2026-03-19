#!/usr/bin/env python3
"""Tests for AlAnbiyaEnsembleProphets (QSM-321)."""
import pytest
from science.al_anbiya_ensemble_prophets.al_anbiya_ensemble_prophets import AlAnbiyaEnsembleProphets


class TestAlAnbiyaEnsembleProphets:

    @pytest.fixture
    def model(self):
        return AlAnbiyaEnsembleProphets()

    def test_initialization(self, model):
        assert model.model_id == "QSM-321"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("ŷ" in e or "w_i" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"prophet_predictions": [0.5, 0.7], "true_value": 0.6})
        for key in ("ensemble_prediction", "individual_errors", "ensemble_error", "diversity", "anbiya_score"):
            assert key in result

    def test_uniform_weights_is_mean(self, model):
        preds = [1.0, 3.0]
        result = model.compute({"prophet_predictions": preds, "weights": [1.0, 1.0], "true_value": 0.0})
        assert abs(result["ensemble_prediction"] - 2.0) < 1e-9

    def test_diversity_non_negative(self, model):
        result = model.compute({"prophet_predictions": [0.3, 0.7, 0.5]})
        assert result["diversity"] >= 0.0

    def test_individual_errors_length(self, model):
        preds = [0.5, 0.6, 0.7, 0.8]
        result = model.compute({"prophet_predictions": preds, "true_value": 0.65})
        assert len(result["individual_errors"]) == 4

    def test_anbiya_score_non_negative(self, model):
        result = model.compute({})
        assert result["anbiya_score"] >= 0.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_identical_predictions_zero_diversity(self, model):
        result = model.compute({"prophet_predictions": [0.5, 0.5, 0.5], "true_value": 0.5})
        assert abs(result["diversity"]) < 1e-9
