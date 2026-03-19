#!/usr/bin/env python3
"""Tests for MaaWaterPhaseDiagram (QSM-619)."""
import pytest
from science.maa_water_phase_diagram.maa_water_phase_diagram import MaaWaterPhaseDiagram


class TestMaaWaterPhaseDiagram:

    @pytest.fixture
    def model(self):
        return MaaWaterPhaseDiagram()

    def test_initialization(self, model):
        assert model.model_id == "QSM-619"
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
        for key in ("T_kelvin", "T_celsius", "sat_pressure_Pa", "liquid_density",
                    "triple_point_T", "triple_point_P"):
            assert key in result

    def test_boiling_point_pressure(self, model):
        result = model.compute({"T_kelvin": 373.15})
        assert abs(result["sat_pressure_Pa"] - 101325.0) < 1.0

    def test_triple_point_T(self, model):
        result = model.compute({})
        assert result["triple_point_T"] == 273.16

    def test_triple_point_P(self, model):
        result = model.compute({})
        assert abs(result["triple_point_P"] - 611.657) < 0.01

    def test_density_near_1000_at_4C(self, model):
        result = model.compute({"T_kelvin": 277.15})
        assert abs(result["density_at_max_T"] - 1000.0) < 1.0

    def test_near_triple_flag(self, model):
        result = model.compute({"T_kelvin": 273.16})
        assert result["is_near_triple"] is True

    def test_sat_pressure_positive(self, model):
        result = model.compute({"T_kelvin": 300.0})
        assert result["sat_pressure_Pa"] > 0.0

    def test_celsius_conversion(self, model):
        result = model.compute({"T_kelvin": 373.15})
        assert abs(result["T_celsius"] - 100.0) < 0.01

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
