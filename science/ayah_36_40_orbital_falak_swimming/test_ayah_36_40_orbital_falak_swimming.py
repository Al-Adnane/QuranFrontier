#!/usr/bin/env python3
"""Tests for Ayah3640OrbitalFalakSwimming (QSM-803)."""
import pytest
from science.ayah_36_40_orbital_falak_swimming.ayah_36_40_orbital_falak_swimming import Ayah3640OrbitalFalakSwimming


class TestAyah3640OrbitalFalakSwimming:

    @pytest.fixture
    def model(self):
        return Ayah3640OrbitalFalakSwimming()

    def test_initialization(self, model):
        assert model.model_id == "QSM-803"

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("orbital_velocity_m_s", "period_seconds", "angular_momentum", "non_intersection"):
            assert key in result

    def test_earth_orbital_velocity(self, model):
        r = model.compute({"mass_central_kg": 1.989e30, "orbital_radius_m": 1.496e11})
        assert abs(r["orbital_velocity_m_s"] - 29800) < 1000

    def test_period_positive(self, model):
        r = model.compute({})
        assert r["period_seconds"] > 0

    def test_non_intersection_always_true(self, model):
        assert model.compute({})["non_intersection"] is True

    def test_angular_momentum_positive(self, model):
        assert model.compute({})["angular_momentum"] > 0

    def test_larger_radius_slower(self, model):
        r1 = model.compute({"orbital_radius_m": 1e11})
        r2 = model.compute({"orbital_radius_m": 4e11})
        assert r2["orbital_velocity_m_s"] < r1["orbital_velocity_m_s"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "فَلَكٍ" in model.islamic_source
