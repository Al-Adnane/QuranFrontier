#!/usr/bin/env python3
"""Tests for ZanjabeelGingerThermodynamics (QSM-626)."""
import pytest
from science.zanjabeel_ginger_thermodynamics.zanjabeel_ginger_thermodynamics import ZanjabeelGingerThermodynamics


class TestZanjabeelGingerThermodynamics:

    @pytest.fixture
    def model(self):
        return ZanjabeelGingerThermodynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-626"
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
        for key in ("k_on", "K_d", "K_a", "delta_G_J_mol", "occupancy", "is_thermogenic"):
            assert key in result

    def test_occupancy_range(self, model):
        result = model.compute({"ligand_conc_M": 1e-6})
        assert 0.0 <= result["occupancy"] <= 1.0

    def test_higher_conc_higher_occupancy(self, model):
        r_low = model.compute({"ligand_conc_M": 1e-9})
        r_high = model.compute({"ligand_conc_M": 1e-4})
        assert r_high["occupancy"] > r_low["occupancy"]

    def test_delta_G_negative(self, model):
        result = model.compute({"ligand_conc_M": 1e-4, "k_a": 1e5, "k_off": 0.01})
        assert result["delta_G_J_mol"] < 0.0

    def test_delta_G_kj_mol(self, model):
        result = model.compute({"ligand_conc_M": 1e-4})
        assert abs(result["delta_G_kJ_mol"] - result["delta_G_J_mol"] / 1000.0) < 1e-9

    def test_is_thermogenic_bool(self, model):
        result = model.compute({})
        assert isinstance(result["is_thermogenic"], bool)

    def test_k_d_positive(self, model):
        result = model.compute({"ligand_conc_M": 1e-6})
        assert result["K_d"] > 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
