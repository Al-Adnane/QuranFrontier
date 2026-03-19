#!/usr/bin/env python3
"""Tests for SalahCelestialMechanics (QSM-204)."""
import math
import pytest
from science.salah_celestial_mechanics.salah_celestial_mechanics import SalahCelestialMechanics


class TestSalahCelestialMechanics:

    @pytest.fixture
    def model(self):
        return SalahCelestialMechanics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-204"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("declination" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"latitude": 21.4225, "longitude": 39.8262, "day_of_year": 172})
        for key in ("solar_declination", "solar_noon", "dhuhr_angle",
                    "asr_shadow_ratio", "maghrib_angle", "salah_score"):
            assert key in result

    def test_solar_declination_range(self, model):
        for day in [1, 80, 172, 265, 355]:
            result = model.compute({"day_of_year": day})
            assert -23.5 <= result["solar_declination"] <= 23.5

    def test_salah_score_range(self, model):
        result = model.compute({"latitude": 51.5, "day_of_year": 100})
        assert 0.0 <= result["salah_score"] < 1.0

    def test_solar_noon_mecca(self, model):
        # Mecca longitude ~39.83, solar noon ≈ 12 - 39.83/15 ≈ 9.34
        result = model.compute({"latitude": 21.4225, "longitude": 39.8262})
        assert abs(result["solar_noon"] - (12.0 - 39.8262 / 15.0)) < 0.01

    def test_summer_declination_positive(self, model):
        result = model.compute({"day_of_year": 172})
        assert result["solar_declination"] > 0

    def test_winter_declination_negative(self, model):
        result = model.compute({"day_of_year": 355})
        assert result["solar_declination"] < 0

    def test_asr_shadow_ratio_positive(self, model):
        result = model.compute({"latitude": 21.0, "day_of_year": 172})
        assert result["asr_shadow_ratio"] > 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
