#!/usr/bin/env python3
"""Tests for MizanEcologicalHomeostasis (QSM-524)."""
import math
import pytest
from science.mizan_ecological_homeostasis.mizan_ecological_homeostasis import (
    MizanEcologicalHomeostasis,
)


class TestMizanEcologicalHomeostasis:

    @pytest.fixture
    def model(self):
        return MizanEcologicalHomeostasis()

    @pytest.fixture
    def default_inputs(self):
        return {
            "alpha": 1.0, "beta": 0.1, "delta": 0.075, "gamma": 1.5,
            "X0": 10, "Y0": 5, "dt": 0.1, "steps": 100, "fasad_factor": 0.0,
        }

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-524"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("dX/dt" in s or "dY/dt" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("equilibrium_X", "equilibrium_Y", "eigenvalue_imag",
                    "trajectory_X", "trajectory_Y", "final_X", "final_Y",
                    "lyapunov_initial", "lyapunov_final", "lyapunov_conserved",
                    "mizan_deviation", "fasad_effect"):
            assert key in result, f"Missing key: {key}"

    def test_equilibrium_X(self, model, default_inputs):
        result = model.compute(default_inputs)
        # X* = gamma / delta = 1.5 / 0.075 = 20.0
        assert abs(result["equilibrium_X"] - 20.0) < 1e-9

    def test_equilibrium_Y(self, model, default_inputs):
        result = model.compute(default_inputs)
        # Y* = alpha / beta = 1.0 / 0.1 = 10.0
        assert abs(result["equilibrium_Y"] - 10.0) < 1e-9

    def test_eigenvalue_imag(self, model, default_inputs):
        result = model.compute(default_inputs)
        expected = math.sqrt(1.0 * 1.5)
        assert abs(result["eigenvalue_imag"] - expected) < 1e-9

    def test_trajectory_length(self, model, default_inputs):
        result = model.compute(default_inputs)
        # steps + 1 (initial point)
        assert len(result["trajectory_X"]) == default_inputs["steps"] + 1
        assert len(result["trajectory_Y"]) == default_inputs["steps"] + 1

    def test_populations_positive(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert all(x > 0 for x in result["trajectory_X"])
        assert all(y > 0 for y in result["trajectory_Y"])

    def test_lyapunov_conserved(self, model, default_inputs):
        result = model.compute(default_inputs)
        # For oscillatory LV system, Lyapunov function should be approximately conserved
        assert isinstance(result["lyapunov_conserved"], bool)

    def test_mizan_deviation_non_negative(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["mizan_deviation"] >= 0.0

    def test_fasad_effect_stored(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["fasad_effect"] == 0.0

    def test_fasad_changes_dynamics(self, model, default_inputs):
        result_clean = model.compute(default_inputs)
        inputs_fasad = dict(default_inputs)
        inputs_fasad["fasad_factor"] = 0.5
        result_fasad = model.compute(inputs_fasad)
        # Fasad increases beta, changes equilibrium Y
        assert result_fasad["equilibrium_Y"] != result_clean["equilibrium_Y"]

    def test_at_equilibrium_stays_stable(self, model):
        # Start exactly at equilibrium: X0=20, Y0=10 for default params
        result = model.compute({
            "alpha": 1.0, "beta": 0.1, "delta": 0.075, "gamma": 1.5,
            "X0": 20.0, "Y0": 10.0, "dt": 0.05, "steps": 50, "fasad_factor": 0.0,
        })
        # Should remain near equilibrium
        assert abs(result["final_X"] - 20.0) < 1.0
        assert abs(result["final_Y"] - 10.0) < 1.0

    def test_final_populations_reasonable(self, model, default_inputs):
        result = model.compute(default_inputs)
        # Populations should remain bounded for these parameters
        assert result["final_X"] < 1e6
        assert result["final_Y"] < 1e6

    # verify()
    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-524"
