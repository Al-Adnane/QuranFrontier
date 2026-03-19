#!/usr/bin/env python3
"""Tests for AlNajmStellarDynamics (QSM-353)."""
import math
import pytest
from science.al_najm_stellar_dynamics.al_najm_stellar_dynamics import AlNajmStellarDynamics

_L_SUN = 3.828e26
_R_SUN = 6.957e8
_T_SUN = 5778.0


class TestAlNajmStellarDynamics:

    @pytest.fixture
    def model(self):
        return AlNajmStellarDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-353"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"stellar_mass": 1.0})
        for key in ("luminosity", "radius", "temperature", "lifetime_gyr", "najm_score"):
            assert key in result

    def test_solar_mass_gives_solar_values(self, model):
        result = model.compute({"stellar_mass": 1.0})
        assert abs(result["luminosity"] - _L_SUN) < 1.0
        assert abs(result["radius"] - _R_SUN) < 1.0
        assert abs(result["temperature"] - _T_SUN) < 1.0

    def test_massive_star_higher_luminosity(self, model):
        r1 = model.compute({"stellar_mass": 1.0})
        r2 = model.compute({"stellar_mass": 5.0})
        assert r2["luminosity"] > r1["luminosity"]

    def test_massive_star_shorter_lifetime(self, model):
        r1 = model.compute({"stellar_mass": 1.0})
        r2 = model.compute({"stellar_mass": 10.0})
        assert r2["lifetime_gyr"] < r1["lifetime_gyr"]

    def test_najm_score_range(self, model):
        result = model.compute({"stellar_mass": 2.0})
        assert 0.0 <= result["najm_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-353"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_low_mass_low_temperature(self, model):
        r1 = model.compute({"stellar_mass": 0.3})
        r2 = model.compute({"stellar_mass": 3.0})
        assert r2["temperature"] > r1["temperature"]

    def test_lifetime_positive(self, model):
        result = model.compute({"stellar_mass": 0.5})
        assert result["lifetime_gyr"] > 0
