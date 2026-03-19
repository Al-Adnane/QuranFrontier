#!/usr/bin/env python3
"""Tests for IdrisCelestialElevation (QSM-651)."""
import math
import pytest
from science.idris_celestial_elevation.idris_celestial_elevation import IdrisCelestialElevation


class TestIdrisCelestialElevation:

    @pytest.fixture
    def model(self):
        return IdrisCelestialElevation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-651"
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
        for key in ("escape_velocity_m_s", "circular_orbit_v_m_s", "potential_energy_J"):
            assert key in result

    def test_escape_is_sqrt2_circular(self, model):
        v_esc = model.escape_velocity(model.R_EARTH)
        v_circ = model.circular_orbit_velocity(model.R_EARTH)
        assert abs(v_esc / v_circ - math.sqrt(2)) < 1e-6

    def test_earth_escape_velocity(self, model):
        v_esc = model.escape_velocity(model.R_EARTH)
        assert abs(v_esc / 1000.0 - 11.2) < 0.2

    def test_potential_negative(self, model):
        U = model.gravitational_potential(model.R_EARTH)
        assert U < 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
