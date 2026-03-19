#!/usr/bin/env python3
"""Tests for ZaitOliveBiochemistry (QSM-623)."""
import pytest
from science.zait_olive_biochemistry.zait_olive_biochemistry import ZaitOliveBiochemistry


class TestZaitOliveBiochemistry:

    @pytest.fixture
    def model(self):
        return ZaitOliveBiochemistry()

    def test_initialization(self, model):
        assert model.model_id == "QSM-623"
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
        for key in ("T_celsius", "T_kelvin", "viscosity_Pa_s", "is_liquid",
                    "melting_point_C", "degree_unsaturation"):
            assert key in result

    def test_higher_T_lower_viscosity(self, model):
        r_hot = model.compute({"T_celsius": 60.0})
        r_cold = model.compute({"T_celsius": 20.0})
        assert r_hot["viscosity_Pa_s"] < r_cold["viscosity_Pa_s"]

    def test_is_liquid_above_mp(self, model):
        result = model.compute({"T_celsius": 20.0})
        assert result["is_liquid"] is True

    def test_is_solid_below_mp(self, model):
        result = model.compute({"T_celsius": 10.0})
        assert result["is_liquid"] is False

    def test_dbe_two(self, model):
        # C18H34O2: DBE = (2*18+2-34)/2 = 2 (carboxyl C=O + alkene C=C)
        result = model.compute({})
        assert result["degree_unsaturation"] == 2

    def test_melting_point_value(self, model):
        result = model.compute({})
        assert abs(result["melting_point_C"] - 13.4) < 0.1

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
