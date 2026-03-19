#!/usr/bin/env python3
"""Tests for QadarPidControlSystem (QSM-522)."""
import pytest
from science.qadar_pid_control_system.qadar_pid_control_system import QadarPidControlSystem


class TestQadarPidControlSystem:

    @pytest.fixture
    def model(self):
        return QadarPidControlSystem()

    @pytest.fixture
    def default_inputs(self):
        return {
            "Kp": 1.2, "Ki": 0.5, "Kd": 0.1,
            "setpoint": 1.0, "initial_state": 0.3,
            "disturbances": [0.1, -0.2, 0.05, 0.0],
            "dt": 0.1, "steps": 20,
        }

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-522"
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
        assert any("Kp" in s or "PID" in s or "e(t)" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("trajectory", "error_trajectory", "control_trajectory",
                    "final_state", "final_error", "integral_error",
                    "steady_state_error_theory", "converged"):
            assert key in result, f"Missing key: {key}"

    def test_trajectory_length(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert len(result["trajectory"]) == default_inputs["steps"]

    def test_error_trajectory_length(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert len(result["error_trajectory"]) == default_inputs["steps"]

    def test_control_trajectory_length(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert len(result["control_trajectory"]) == default_inputs["steps"]

    def test_pid_reduces_error(self, model):
        # Without disturbances, PID should reduce error
        result = model.compute({
            "Kp": 2.0, "Ki": 1.0, "Kd": 0.2,
            "setpoint": 1.0, "initial_state": 0.0,
            "disturbances": [0.0], "dt": 0.1, "steps": 80,
        })
        assert abs(result["final_error"]) < 1.0  # error reduced from initial 1.0

    def test_converged_flag(self, model):
        result = model.compute({
            "Kp": 2.0, "Ki": 2.0, "Kd": 0.5,
            "setpoint": 1.0, "initial_state": 1.0,
            "disturbances": [0.0], "dt": 0.1, "steps": 10,
        })
        # Starting at setpoint with no disturbance should stay near setpoint
        assert isinstance(result["converged"], bool)

    def test_steady_state_error_formula(self, model):
        result = model.compute({"Kp": 2.0, "Ki": 0.0, "Kd": 0.0,
                                "setpoint": 1.0, "initial_state": 0.0,
                                "disturbances": [0.0], "dt": 0.1, "steps": 5})
        expected = 1.0 / (1.0 + 2.0)
        assert abs(result["steady_state_error_theory"] - expected) < 1e-9

    def test_final_state_is_float(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result["final_state"], float)

    def test_disturbance_cycling(self, model):
        # Disturbance list shorter than steps should not crash
        result = model.compute({
            "Kp": 1.0, "Ki": 0.0, "Kd": 0.0,
            "setpoint": 1.0, "initial_state": 0.5,
            "disturbances": [0.01], "dt": 0.1, "steps": 15,
        })
        assert len(result["trajectory"]) == 15

    def test_empty_disturbances_defaults(self, model):
        result = model.compute({
            "Kp": 1.0, "Ki": 0.5, "Kd": 0.1,
            "setpoint": 1.0, "initial_state": 0.5,
            "disturbances": [], "dt": 0.1, "steps": 10,
        })
        assert len(result["trajectory"]) == 10

    def test_integral_accumulates(self, model):
        result = model.compute({
            "Kp": 0.0, "Ki": 1.0, "Kd": 0.0,
            "setpoint": 1.0, "initial_state": 0.0,
            "disturbances": [0.0], "dt": 0.1, "steps": 20,
        })
        # Integral term should be positive (error is positive)
        assert result["integral_error"] > 0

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
        assert result["model_id"] == "QSM-522"
