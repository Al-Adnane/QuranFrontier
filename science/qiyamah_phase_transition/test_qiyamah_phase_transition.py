#!/usr/bin/env python3
"""Tests for QiyamahPhaseTransition (QSM-527)."""
import math
import pytest
from science.qiyamah_phase_transition.qiyamah_phase_transition import QiyamahPhaseTransition


class TestQiyamahPhaseTransition:

    @pytest.fixture
    def model(self):
        return QiyamahPhaseTransition()

    @pytest.fixture
    def default_result(self, model):
        return model.compute({
            "a_initial": 1.0, "a_final": -1.0, "b": 0.5,
            "phi_initial": 1.0, "temperature_steps": 20,
        })

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-527"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Landau" in s or "phase" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_result):
        for key in ("a_values", "phi_trajectory", "free_energy_traj",
                    "critical_step", "order_param_jump", "latent_heat", "final_phi"):
            assert key in default_result

    def test_trajectory_length(self, model, default_result):
        assert len(default_result["phi_trajectory"]) == 20
        assert len(default_result["a_values"]) == 20
        assert len(default_result["free_energy_traj"]) == 20

    def test_critical_step_detected(self, model, default_result):
        assert default_result["critical_step"] >= 0

    def test_phi_non_negative(self, model, default_result):
        for phi in default_result["phi_trajectory"]:
            assert phi >= 0.0

    def test_latent_heat_non_negative(self, model, default_result):
        assert default_result["latent_heat"] >= 0.0

    def test_final_phi_positive_when_a_negative(self, model):
        # When a_final < 0 and b > 0, equilibrium phi = sqrt(-a/2b) > 0
        result = model.compute({"a_initial": 1.0, "a_final": -2.0, "b": 1.0,
                                 "phi_initial": 1.0, "temperature_steps": 10})
        assert result["final_phi"] > 0.0

    def test_final_phi_zero_when_a_positive(self, model):
        # When a stays positive, equilibrium is phi = 0
        result = model.compute({"a_initial": 1.0, "a_final": 0.5, "b": 1.0,
                                 "phi_initial": 1.0, "temperature_steps": 10})
        assert result["final_phi"] == 0.0

    def test_order_param_jump_non_negative(self, model, default_result):
        assert default_result["order_param_jump"] >= 0.0

    def test_sur_amplitude_present(self, model, default_result):
        assert "sur_amplitude" in default_result
        assert default_result["sur_amplitude"] >= 0.0

    def test_a_values_sweep(self, model, default_result):
        # First value should be a_initial, last should be a_final
        assert abs(default_result["a_values"][0] - 1.0) < 1e-9
        assert abs(default_result["a_values"][-1] - (-1.0)) < 1e-9

    def test_custom_steps(self, model):
        result = model.compute({"temperature_steps": 5})
        assert len(result["phi_trajectory"]) == 5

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
        assert result["model_id"] == "QSM-527"
