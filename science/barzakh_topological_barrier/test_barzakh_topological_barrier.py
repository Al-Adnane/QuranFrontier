#!/usr/bin/env python3
"""Tests for BarzakhTopologicalBarrier (QSM-519)."""
import math
import pytest
from science.barzakh_topological_barrier.barzakh_topological_barrier import BarzakhTopologicalBarrier


class TestBarzakhTopologicalBarrier:

    @pytest.fixture
    def model(self):
        return BarzakhTopologicalBarrier()

    @pytest.fixture
    def default_inputs(self):
        return {
            "D_fresh": 1e-9,
            "D_salt": 1e-9,
            "kappa": 1e-12,
            "thickness": 0.01,
            "concentration_A": 0.0,
            "concentration_B": 0.035,
            "time": 3600,
        }

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-519"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "55:19" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("diffusion" in s.lower() or "∂c" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("J" in e or "flux" in e.lower() for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("barrier_flux", "separation_index", "winding_number",
                    "mixing_fraction", "concentration_A_final",
                    "concentration_B_final", "permeability_ratio"):
            assert key in result

    def test_separation_index_range(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert 0.0 <= result["separation_index"] <= 1.0

    def test_mixing_fraction_range(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert 0.0 <= result["mixing_fraction"] <= 1.0

    def test_separation_plus_mixing_equals_one(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert abs(result["separation_index"] + result["mixing_fraction"] - 1.0) < 1e-10

    def test_low_permeability_better_barrier(self, model):
        base = {"D_fresh": 1e-9, "D_salt": 1e-9, "thickness": 0.01,
                "concentration_A": 0.0, "concentration_B": 0.035, "time": 3600}
        r_low = model.compute({**base, "kappa": 1e-15})
        r_high = model.compute({**base, "kappa": 1e-6})
        assert r_low["separation_index"] >= r_high["separation_index"]

    def test_zero_concentration_difference(self, model):
        result = model.compute({
            "D_fresh": 1e-9, "D_salt": 1e-9, "kappa": 1e-12,
            "thickness": 0.01, "concentration_A": 0.01,
            "concentration_B": 0.01, "time": 3600,
        })
        assert result["mixing_fraction"] == 0.0
        assert result["separation_index"] == 1.0

    def test_winding_number_integer(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["winding_number"] in (0, 1, -1)

    def test_barrier_flux_negative_for_salt_to_fresh(self, model, default_inputs):
        # Flux goes from high (B=0.035) to low (A=0.0): J should be negative
        result = model.compute(default_inputs)
        assert result["barrier_flux"] <= 0

    def test_permeability_ratio_positive(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["permeability_ratio"] > 0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "separation_index" in result

    def test_concentration_A_increases_over_time(self, model, default_inputs):
        result = model.compute(default_inputs)
        # Fresh side (A) should gain some salinity (concentration increases toward B)
        assert result["concentration_A_final"] >= default_inputs["concentration_A"]

    # verify()
    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-519"
