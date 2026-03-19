#!/usr/bin/env python3
"""Tests for FilBiomechanicalScaling (QSM-673)."""
import pytest
from science.fil_biomechanical_scaling.fil_biomechanical_scaling import FilBiomechanicalScaling


class TestFilBiomechanicalScaling:

    @pytest.fixture
    def model(self):
        return FilBiomechanicalScaling()

    def test_initialization(self, model):
        assert model.model_id == "QSM-673"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("metabolic_rate_W", "specific_metabolic", "stride_frequency"):
            assert key in result

    def test_larger_mass_higher_metabolic(self, model):
        r_small = model.compute({"body_mass_kg": 1.0})
        r_large = model.compute({"body_mass_kg": 4000.0})
        assert r_large["metabolic_rate_W"] > r_small["metabolic_rate_W"]

    def test_larger_mass_lower_specific(self, model):
        r_small = model.compute({"body_mass_kg": 0.02})
        r_large = model.compute({"body_mass_kg": 4000.0})
        assert r_large["specific_metabolic"] < r_small["specific_metabolic"]

    def test_scaling_exponent(self, model):
        result = model.compute({})
        assert abs(result["scaling_check"] - 0.75) < 1e-9

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
