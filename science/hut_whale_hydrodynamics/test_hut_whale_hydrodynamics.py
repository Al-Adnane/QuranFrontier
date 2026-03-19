#!/usr/bin/env python3
"""Tests for HutWhaleHydrodynamics (QSM-641)."""
import pytest
from science.hut_whale_hydrodynamics.hut_whale_hydrodynamics import HutWhaleHydrodynamics


class TestHutWhaleHydrodynamics:

    @pytest.fixture
    def model(self):
        return HutWhaleHydrodynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-641"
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
        for key in ("reynolds_number", "drag_force_N", "power_W"):
            assert key in result

    def test_whale_turbulent(self, model):
        Re = model.reynolds_number(5.0, 20.0)
        assert Re > 1e6

    def test_power_v_cubed(self, model):
        P1 = model.propulsive_power(2.0, 100.0)
        P2 = model.propulsive_power(4.0, 100.0)
        assert abs(P2 / P1 - 8.0) < 0.01

    def test_drag_positive(self, model):
        assert model.drag_force(5.0, 100.0) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
