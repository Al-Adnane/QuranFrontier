#!/usr/bin/env python3
"""Tests for Ayah3054StrengthCurveLifecycle (QSM-825)."""
import pytest
from science.ayah_30_54_strength_curve_lifecycle.ayah_30_54_strength_curve_lifecycle import Ayah3054StrengthCurveLifecycle


class TestAyah3054StrengthCurveLifecycle:

    @pytest.fixture
    def model(self):
        return Ayah3054StrengthCurveLifecycle()

    def test_initialization(self, model):
        assert model.model_id == "QSM-825"

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"age_years": 30.0})
        for key in ("strength", "phase", "decline_rate", "shayba_index"):
            assert key in result

    def test_peak_strength(self, model):
        result = model.compute({"age_years": 30.0, "peak_age": 30.0, "max_strength": 100.0})
        assert abs(result["strength"] - 100.0) < 0.1

    def test_phases(self, model):
        assert model.compute({"age_years": 5.0})["phase"] == "daaf_1"
        assert model.compute({"age_years": 30.0})["phase"] == "quwwa"
        assert model.compute({"age_years": 70.0})["phase"] == "daaf_2"

    def test_shayba_index(self, model):
        assert model.compute({"age_years": 30.0})["shayba_index"] == 0.0
        assert model.compute({"age_years": 80.0})["shayba_index"] > 0

    def test_inverted_u(self, model):
        s5 = model.compute({"age_years": 5.0})["strength"]
        s30 = model.compute({"age_years": 30.0})["strength"]
        s80 = model.compute({"age_years": 80.0})["strength"]
        assert s30 > s5 and s30 > s80

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "الروم" in model.islamic_source
