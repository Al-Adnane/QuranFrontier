#!/usr/bin/env python3
"""Tests for SabrTemporalDiscounting (QSM-056b)."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
import pytest
from science.sabr_temporal_discounting.sabr_temporal_discounting import SabrTemporalDiscounting


class TestSabrTemporalDiscounting:

    @pytest.fixture
    def model(self):
        return SabrTemporalDiscounting()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-056b"
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"
        assert "Bellman" in model.framework or "Dynamic" in model.framework

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert any("Bellman" in s or "MDP" in s for s in structures)
        assert any("willpower" in s.lower() or "Willpower" in s for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert any("Bellman" in eq or "V*" in eq for eq in equations)
        assert any("gamma" in eq for eq in equations)

    def test_compute_default(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "optimal_policy" in result
        assert "willpower_reserve" in result
        assert "sabr_value" in result

    def test_optimal_policy_length(self, model):
        T = 8
        result = model.compute({"time_steps": T, "future_reward": 100.0})
        assert len(result["optimal_policy"]) == T + 1

    def test_optimal_policy_valid_actions(self, model):
        result = model.compute({})
        valid = {"wait", "yield"}
        assert all(a in valid for a in result["optimal_policy"])

    def test_willpower_reserve_bounds(self, model):
        result = model.compute({
            "future_reward": 100.0, "time_steps": 5, "temptation": 0.3
        })
        assert 0.0 <= result["willpower_reserve"] <= 1.0

    def test_sabr_score_bounds(self, model):
        result = model.compute({
            "future_reward": 100.0, "time_steps": 10, "temptation": 0.4
        })
        assert 0.0 <= result["sabr_score"] <= 1.0

    def test_patient_gamma_higher_sabr(self, model):
        """Higher gamma (patience factor) should give higher sabr score."""
        r_patient = model.compute({
            "future_reward": 100.0, "time_steps": 5,
            "temptation": 0.2, "gamma": 0.99,
        })
        r_impatient = model.compute({
            "future_reward": 100.0, "time_steps": 5,
            "temptation": 0.2, "gamma": 0.3,
        })
        assert r_patient["sabr_score"] >= r_impatient["sabr_score"]

    def test_willpower_trace_length(self, model):
        T = 6
        result = model.compute({"time_steps": T})
        assert len(result["willpower_trace"]) == T + 1

    def test_willpower_trace_decreasing_with_temptation(self, model):
        """Willpower should not increase when waiting under temptation."""
        result = model.compute({
            "time_steps": 5, "temptation": 0.5,
            "gamma": 0.95, "initial_willpower": 1.0
        })
        trace = result["willpower_trace"]
        # willpower can only decrease or stay same
        assert all(trace[i + 1] <= trace[i] + 1e-4 for i in range(len(trace) - 1))

    def test_patience_ratio_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["patience_ratio"] <= 1.0

    def test_verse_reference_present(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "2:153" in result["verse_reference"] or "39:10" in result["verse_reference"]

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0
        assert all(c["passed"] for c in result["checks"])

    def test_non_dict_input_handled(self, model):
        result = model.compute(None)
        assert isinstance(result, dict)

    def test_wait_fraction_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["wait_fraction"] <= 1.0
