#!/usr/bin/env python3
"""Tests for Ayah5533EscapeVelocitySultan (QSM-804)."""
import pytest
from science.ayah_55_33_escape_velocity_sultan.ayah_55_33_escape_velocity_sultan import Ayah5533EscapeVelocitySultan


class TestAyah5533EscapeVelocitySultan:

    @pytest.fixture
    def model(self):
        return Ayah5533EscapeVelocitySultan()

    def test_initialization(self, model):
        assert model.model_id == "QSM-804"

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("escape_velocity_m_s", "binding_energy_J", "sultan_required", "can_escape"):
            assert key in result

    def test_earth_escape_velocity(self, model):
        r = model.compute({"planet_mass_kg": 5.972e24, "planet_radius_m": 6.371e6})
        assert abs(r["escape_velocity_m_s"] - 11186) < 100

    def test_no_energy_no_escape(self, model):
        r = model.compute({"available_energy": 0.0})
        assert r["can_escape"] is False

    def test_sufficient_energy_escapes(self, model):
        r = model.compute({"available_energy": 1e20})
        assert r["can_escape"] is True

    def test_sultan_required_positive(self, model):
        assert model.compute({})["sultan_required"] > 0

    def test_binding_energy_positive(self, model):
        assert model.compute({})["binding_energy_J"] > 0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "بِسُلْطَانٍ" in model.islamic_source
