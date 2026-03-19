#!/usr/bin/env python3
"""Tests for TinClayMaterials (QSM-621)."""
import pytest
from science.tin_clay_materials.tin_clay_materials import TinClayMaterials


class TestTinClayMaterials:

    @pytest.fixture
    def model(self):
        return TinClayMaterials()

    def test_initialization(self, model):
        assert model.model_id == "QSM-621"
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
        for key in ("bragg_angle_rad", "bragg_angle_deg", "two_theta_deg",
                    "d_spacing_angstrom", "valid_reflection", "formula"):
            assert key in result

    def test_valid_bragg_reflection(self, model):
        result = model.compute({"wavelength_m": 1.54e-10, "order_n": 1})
        assert result["valid_reflection"] is True

    def test_d_spacing_angstrom(self, model):
        result = model.compute({})
        assert abs(result["d_spacing_angstrom"] - 7.14) < 0.01

    def test_two_theta_positive(self, model):
        result = model.compute({})
        assert result["two_theta_deg"] > 0.0

    def test_formula_kaolinite(self, model):
        result = model.compute({})
        assert "Al" in result["formula"]

    def test_two_theta_twice_theta(self, model):
        result = model.compute({})
        import math
        assert abs(result["two_theta_deg"] - 2 * result["bragg_angle_deg"]) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
