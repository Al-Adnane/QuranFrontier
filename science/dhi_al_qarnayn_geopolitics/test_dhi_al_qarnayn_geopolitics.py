#!/usr/bin/env python3
"""Tests for DhiAlQarnaynGeopolitics (QSM-644)."""
import pytest
from science.dhi_al_qarnayn_geopolitics.dhi_al_qarnayn_geopolitics import DhiAlQarnaynGeopolitics


class TestDhiAlQarnaynGeopolitics:

    @pytest.fixture
    def model(self):
        return DhiAlQarnaynGeopolitics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-644"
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
        for key in ("wall_stress_MPa", "barrier_strength_MN", "safety_factor"):
            assert key in result

    def test_thickness_increases_strength(self, model):
        S1 = model.barrier_strength(200e6, 100.0, 2.0)
        S2 = model.barrier_strength(200e6, 100.0, 4.0)
        assert S2 > S1

    def test_safety_factor_gt_1(self, model):
        sf = model.safety_factor(1e9, 0.5e9)
        assert sf > 1.0

    def test_stress_positive(self, model):
        sigma = model.wall_stress(1e6, 100.0, 5.0)
        assert sigma > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
