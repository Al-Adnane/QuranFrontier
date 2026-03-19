#!/usr/bin/env python3
"""Tests for AlGhashiyahOverwhelmingShock (QSM-388)."""
import pytest
from science.al_ghashiyah_overwhelming_shock.al_ghashiyah_overwhelming_shock import AlGhashiyahOverwhelmingShock


class TestAlGhashiyahOverwhelmingShock:

    @pytest.fixture
    def model(self):
        return AlGhashiyahOverwhelmingShock()

    def test_initialization(self, model):
        assert model.model_id == "QSM-388"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Rankine" in s or "shock" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"mach_number": 2.0})
        for key in ("density_ratio", "pressure_ratio", "temperature_ratio", "ghashiyah_score"):
            assert key in result

    def test_density_ratio_mach2(self, model):
        result = model.compute({"mach_number": 2.0})
        assert abs(result["density_ratio"] - 2.6667) < 0.01

    def test_pressure_ratio_mach2(self, model):
        result = model.compute({"mach_number": 2.0})
        # p2/p1 = (2*1.4*4 - 0.4)/2.4 = (11.2-0.4)/2.4 = 10.8/2.4 = 4.5
        assert abs(result["pressure_ratio"] - 4.5) < 0.01

    def test_ratios_equal_1_at_mach1(self, model):
        result = model.compute({"mach_number": 1.0})
        assert abs(result["density_ratio"] - 1.0) < 0.01
        assert abs(result["pressure_ratio"] - 1.0) < 0.01

    def test_stronger_shock_higher_density_ratio(self, model):
        r2 = model.compute({"mach_number": 2.0})
        r5 = model.compute({"mach_number": 5.0})
        assert r5["density_ratio"] > r2["density_ratio"]

    def test_ghashiyah_score_range(self, model):
        result = model.compute({"mach_number": 3.0})
        assert 0.0 <= result["ghashiyah_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-388"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "88" in model.islamic_source
