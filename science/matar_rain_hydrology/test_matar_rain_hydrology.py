#!/usr/bin/env python3
"""Tests for MatarRainHydrology (QSM-630)."""
import pytest
from science.matar_rain_hydrology.matar_rain_hydrology import MatarRainHydrology


class TestMatarRainHydrology:

    @pytest.fixture
    def model(self):
        return MatarRainHydrology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-630"
        assert model.name is not None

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
        result = model.compute({})
        for key in ("evaporation_kg_m2_s", "latent_heat_W_m2", "runoff_mm_day"):
            assert key in result

    def test_evaporation_positive(self, model):
        E = model.evaporation_flux(5.0, 25.0, 0.01)
        assert E > 0

    def test_wind_drives_evaporation(self, model):
        E1 = model.evaporation_flux(2.0, 25.0, 0.01)
        E2 = model.evaporation_flux(10.0, 25.0, 0.01)
        assert E2 > E1

    def test_runoff_non_negative(self, model):
        Q = model.runoff(1.0, 5.0, 5.0)
        assert Q >= 0.0

    def test_saturation_humidity_increases_with_T(self, model):
        q1 = model.saturation_specific_humidity(10.0)
        q2 = model.saturation_specific_humidity(30.0)
        assert q2 > q1

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
