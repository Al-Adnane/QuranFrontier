#!/usr/bin/env python3
"""Tests for AlRumHistoricalPrediction (QSM-330)."""
import pytest
from science.al_rum_historical_prediction.al_rum_historical_prediction import AlRumHistoricalPrediction


class TestAlRumHistoricalPrediction:

    @pytest.fixture
    def model(self):
        return AlRumHistoricalPrediction()

    def test_initialization(self, model):
        assert model.model_id == "QSM-330"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("X_t" in e or "phi" in e.lower() or "φ" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"history": [1, 2, 3, 4, 5], "forecast_steps": 3})
        for key in ("forecast", "ar_coefficients", "prediction_error", "rum_score"):
            assert key in result

    def test_forecast_length(self, model):
        result = model.compute({"history": [1.0]*10, "forecast_steps": 4})
        assert len(result["forecast"]) == 4

    def test_ar_coefficients_list(self, model):
        result = model.compute({"history": [1, 2, 3, 4, 5, 6], "forecast_steps": 2})
        assert isinstance(result["ar_coefficients"], list)
        assert len(result["ar_coefficients"]) >= 1

    def test_rum_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["rum_score"] <= 1.0

    def test_prediction_error_non_negative(self, model):
        result = model.compute({"history": [1.0, 2.0, 3.0, 4.0, 5.0]})
        assert result["prediction_error"] >= 0.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_constant_series_low_error(self, model):
        result = model.compute({"history": [5.0]*10, "forecast_steps": 3})
        assert result["prediction_error"] < 1e-6
