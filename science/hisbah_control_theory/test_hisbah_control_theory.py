#!/usr/bin/env python3
"""Tests for HisbahControlTheory (QSM-244)."""
import pytest
from science.hisbah_control_theory.hisbah_control_theory import HisbahControlTheory


class TestHisbahControlTheory:

    @pytest.fixture
    def model(self):
        return HisbahControlTheory()

    def test_initialization(self, model):
        assert model.model_id == "QSM-244"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("PID" in s or "Kp" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("Kp" in eq for eq in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"setpoint": 1.0, "measurements": [0.5, 0.7, 0.9],
                                "Kp": 1.0, "Ki": 0.1, "Kd": 0.05})
        for key in ("errors", "control_outputs", "final_error",
                    "integral_error", "steady_state_error", "hisbah_score"):
            assert key in result

    def test_zero_error_at_setpoint(self, model):
        result = model.compute({"setpoint": 5.0, "measurements": [5.0, 5.0, 5.0],
                                "Kp": 1.0, "Ki": 0.1, "Kd": 0.0})
        assert abs(result["final_error"]) < 1e-9

    def test_perfect_hisbah_score(self, model):
        result = model.compute({"setpoint": 1.0, "measurements": [1.0, 1.0],
                                "Kp": 1.0, "Ki": 0.0, "Kd": 0.0})
        assert abs(result["hisbah_score"] - 1.0) < 1e-9

    def test_hisbah_score_range(self, model):
        result = model.compute({"setpoint": 10.0, "measurements": [1.0, 2.0, 3.0],
                                "Kp": 0.5, "Ki": 0.0, "Kd": 0.0})
        assert 0.0 < result["hisbah_score"] <= 1.0

    def test_errors_length(self, model):
        result = model.compute({"setpoint": 1.0, "measurements": [0.1, 0.3, 0.5, 0.7],
                                "Kp": 1.0, "Ki": 0.1, "Kd": 0.05})
        assert len(result["errors"]) == 4

    def test_control_outputs_length(self, model):
        result = model.compute({"setpoint": 1.0, "measurements": [0.0, 0.5, 1.0],
                                "Kp": 1.0, "Ki": 0.1, "Kd": 0.05})
        assert len(result["control_outputs"]) == 3

    def test_islamic_source(self, model):
        assert "3:104" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)
