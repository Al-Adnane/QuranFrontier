#!/usr/bin/env python3
"""Tests for MursilatAtmosphericVortex (QSM-606)."""
import math
import pytest
from science.mursilat_atmospheric_vortex.mursilat_atmospheric_vortex import MursilatAtmosphericVortex


class TestMursilatAtmosphericVortex:

    @pytest.fixture
    def model(self):
        return MursilatAtmosphericVortex()

    def test_initialization(self, model):
        assert model.model_id == "QSM-606"
        assert model.name is not None
        assert model.framework is not None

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
        result = model.compute({"omega": 1.0, "R": 1.0, "r": 0.5})
        for key in ("v_theta", "circulation", "v_max", "is_core", "vorticity"):
            assert key in result

    def test_core_velocity(self, model):
        result = model.compute({"omega": 2.0, "R": 1.0, "r": 0.5})
        assert abs(result["v_theta"] - 1.0) < 1e-10  # 2*0.5

    def test_exterior_velocity(self, model):
        result = model.compute({"omega": 1.0, "R": 2.0, "r": 4.0})
        assert abs(result["v_theta"] - 1.0) < 1e-10  # 1*4/4 = 1

    def test_velocity_continuous_at_R(self, model):
        r_in = model.compute({"omega": 1.0, "R": 1.0, "r": 0.9999})
        r_out = model.compute({"omega": 1.0, "R": 1.0, "r": 1.0001})
        assert abs(r_in["v_theta"] - r_out["v_theta"]) < 0.01

    def test_circulation_formula(self, model):
        result = model.compute({"omega": 1.0, "R": 2.0})
        assert abs(result["circulation"] - 2 * math.pi * 1.0 * 4.0) < 1e-9

    def test_core_vorticity(self, model):
        result = model.compute({"omega": 3.0, "R": 1.0, "r": 0.5})
        assert abs(result["vorticity"] - 6.0) < 1e-10

    def test_exterior_vorticity_zero(self, model):
        result = model.compute({"omega": 1.0, "R": 1.0, "r": 5.0})
        assert result["vorticity"] == 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
