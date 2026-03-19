#!/usr/bin/env python3
"""Tests for FulkShipHydrodynamics (QSM-572)."""
import pytest
from science.fulk_ship_hydrodynamics.fulk_ship_hydrodynamics import FulkShipHydrodynamics


class TestFulkShipHydrodynamics:

    @pytest.fixture
    def model(self):
        return FulkShipHydrodynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-572"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Buoyancy" in s or "buoyancy" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("buoyant_force_N", "weight_N", "net_vertical_N", "sail_lift_N", "sail_drag_N"):
            assert key in result

    def test_buoyancy_positive(self, model):
        result = model.compute({"displaced_volume": 100.0})
        assert result["buoyant_force_N"] > 0

    def test_archimedes_formula(self, model):
        result = model.compute({"displaced_volume": 1.0})
        expected = 1025.0 * 9.81 * 1.0
        assert abs(result["buoyant_force_N"] - expected) < 1.0

    def test_sail_lift_positive(self, model):
        result = model.compute({"wind_speed_ms": 10.0, "sail_area_m2": 100.0})
        assert result["sail_lift_N"] > 0

    def test_sail_drag_positive(self, model):
        result = model.compute({"wind_speed_ms": 10.0, "sail_area_m2": 100.0})
        assert result["sail_drag_N"] > 0

    def test_lift_greater_than_drag_default_cl(self, model):
        result = model.compute({"wind_speed_ms": 10.0, "sail_area_m2": 100.0, "c_l": 1.2, "c_d": 0.3})
        assert result["sail_lift_N"] > result["sail_drag_N"]

    def test_heavier_ship_more_weight(self, model):
        r1 = model.compute({"ship_mass_kg": 1e5})
        r2 = model.compute({"ship_mass_kg": 2e5})
        assert r2["weight_N"] > r1["weight_N"]

    def test_froude_number_positive(self, model):
        result = model.compute({})
        assert result["froude_number"] >= 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
