#!/usr/bin/env python3
"""Tests for NarFirePlasmaPhysics (QSM-620)."""
import pytest
from science.nar_fire_plasma_physics.nar_fire_plasma_physics import NarFirePlasmaPhysics


class TestNarFirePlasmaPhysics:

    @pytest.fixture
    def model(self):
        return NarFirePlasmaPhysics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-620"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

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
        for key in ("debye_length", "plasma_frequency", "plasma_freq_hz", "debye_number", "is_plasma"):
            assert key in result

    def test_debye_length_positive(self, model):
        result = model.compute({})
        assert result["debye_length"] > 0.0

    def test_plasma_frequency_positive(self, model):
        result = model.compute({})
        assert result["plasma_frequency"] > 0.0

    def test_higher_density_shorter_debye(self, model):
        r1 = model.compute({"n_density": 1e18, "T_kelvin": 10000.0})
        r2 = model.compute({"n_density": 1e20, "T_kelvin": 10000.0})
        assert r2["debye_length"] < r1["debye_length"]

    def test_higher_density_higher_omega_p(self, model):
        r1 = model.compute({"n_density": 1e18, "T_kelvin": 10000.0})
        r2 = model.compute({"n_density": 1e20, "T_kelvin": 10000.0})
        assert r2["plasma_frequency"] > r1["plasma_frequency"]

    def test_is_plasma_bool(self, model):
        result = model.compute({})
        assert isinstance(result["is_plasma"], bool)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
