#!/usr/bin/env python3
"""Tests for IbilCamelThermoregulation (QSM-643)."""
import pytest
from science.ibil_camel_thermoregulation.ibil_camel_thermoregulation import IbilCamelThermoregulation


class TestIbilCamelThermoregulation:

    @pytest.fixture
    def model(self):
        return IbilCamelThermoregulation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-643"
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
        for key in ("heat_stored_J", "water_saved_kg", "survival_time_h"):
            assert key in result

    def test_heat_scales_with_mass(self, model):
        Q1 = model.heat_stored(300.0, 6.0)
        Q2 = model.heat_stored(600.0, 6.0)
        assert abs(Q2 / Q1 - 2.0) < 0.001

    def test_water_saved_positive(self, model):
        w = model.water_saved_kg(model.heat_stored(500.0, 6.0))
        assert w > 0

    def test_survival_time_positive(self, model):
        t = model.survival_time_hours(50.0, 500.0)
        assert t > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
