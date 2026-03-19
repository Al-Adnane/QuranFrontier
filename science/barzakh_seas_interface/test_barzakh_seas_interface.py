#!/usr/bin/env python3
"""Tests for BarzakhSeasInterface (QSM-232)."""
import math
import pytest
from science.barzakh_seas_interface.barzakh_seas_interface import BarzakhSeasInterface


class TestBarzakhSeasInterface:

    @pytest.fixture
    def model(self):
        return BarzakhSeasInterface()

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-232"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "55" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("barzakh" in s.lower() or "mixing" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 4

    # compute() contract
    def test_compute_default_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("density_jump", "barrier_strength", "mixing_length",
                    "interface_stability", "barzakh_score"):
            assert key in result, f"Missing key: {key}"

    def test_density_jump_correct(self, model):
        result = model.compute({"density_1": 1025.0, "density_2": 1000.0})
        assert abs(result["density_jump"] - 25.0) < 1e-8

    def test_zero_time_zero_mixing(self, model):
        result = model.compute({"time": 0.0})
        assert abs(result["mixing_length"]) < 1e-12

    def test_mixing_grows_with_time(self, model):
        r1 = model.compute({"time": 100.0, "diffusion_coeff": 1e-6})
        r2 = model.compute({"time": 10000.0, "diffusion_coeff": 1e-6})
        assert r2["mixing_length"] > r1["mixing_length"]

    def test_barzakh_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["barzakh_score"] < 1.0

    def test_interface_stability_range(self, model):
        result = model.compute({})
        assert 0.0 < result["interface_stability"] <= 1.0

    def test_barrier_scales_with_density_jump(self, model):
        r_low = model.compute({"density_1": 1010.0, "density_2": 1000.0, "time": 0.0})
        r_high = model.compute({"density_1": 1050.0, "density_2": 1000.0, "time": 0.0})
        assert r_high["barrier_strength"] > r_low["barrier_strength"]

    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
