#!/usr/bin/env python3
"""Tests for FarasHorseDynamics (QSM-642)."""
import pytest
from science.faras_horse_dynamics.faras_horse_dynamics import FarasHorseDynamics


class TestFarasHorseDynamics:

    @pytest.fixture
    def model(self):
        return FarasHorseDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-642"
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
        for key in ("kinetic_energy_J", "froude_number", "metabolic_power_W"):
            assert key in result

    def test_ek_scales_v_squared(self, model):
        E1 = model.kinetic_energy(500.0, 10.0)
        E2 = model.kinetic_energy(500.0, 20.0)
        assert abs(E2 / E1 - 4.0) < 0.001

    def test_gallop_froude_high(self, model):
        Fr = model.froude_number(15.0, 1.2)
        assert Fr > 1.0

    def test_metabolic_power_positive(self, model):
        P = model.metabolic_power(500.0, 10.0)
        assert P > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
