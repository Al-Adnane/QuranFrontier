#!/usr/bin/env python3
"""Tests for MaqamatStatMech (QSM-215)."""
import math
import pytest
from science.maqamat_stat_mech.maqamat_stat_mech import MaqamatStatMech


class TestMaqamatStatMech:

    @pytest.fixture
    def model(self):
        return MaqamatStatMech()

    def test_initialization(self, model):
        assert model.model_id == "QSM-215"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("free energy" in s.lower() or "Landau" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"spiritual_temp": 1.0, "magnetization": 0.5, "coupling": 0.1})
        for key in ("free_energy", "entropy", "heat_capacity", "stable_state", "maqam_score"):
            assert key in result

    def test_stable_state_valid(self, model):
        result = model.compute({"spiritual_temp": 1.0, "magnetization": 0.5, "coupling": 0.1})
        assert result["stable_state"] in ("lower_maqam", "higher_maqam")

    def test_maqam_score_range(self, model):
        result = model.compute({"spiritual_temp": 1.0, "magnetization": 0.5, "coupling": 0.1})
        assert 0.0 < result["maqam_score"] < 1.0

    def test_entropy_nonpositive(self, model):
        result = model.compute({"spiritual_temp": 1.0, "magnetization": 0.5, "coupling": 0.1})
        assert result["entropy"] <= 0.0

    def test_large_coupling_lower_free_energy(self, model):
        # small m with large h → more negative: F = aT·m² + bm⁴ - h·m
        r_high = model.compute({"spiritual_temp": 1.0, "magnetization": 0.5, "coupling": 10.0})
        r_low = model.compute({"spiritual_temp": 1.0, "magnetization": 0.1, "coupling": 0.01})
        assert r_high["free_energy"] < r_low["free_energy"]

    def test_higher_maqam_for_negative_free_energy(self, model):
        # Large coupling + large m → negative free energy → higher_maqam
        result = model.compute({"spiritual_temp": 0.1, "magnetization": 2.0, "coupling": 10.0})
        assert result["stable_state"] == "higher_maqam"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)

    def test_islamic_source(self, model):
        assert "Ghazali" in model.islamic_source or "maqam" in model.islamic_source.lower()
