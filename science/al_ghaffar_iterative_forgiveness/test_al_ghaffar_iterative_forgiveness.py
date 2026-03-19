#!/usr/bin/env python3
"""Tests for AlGhaffarIterativeForgiveness (QSM-584)."""
import pytest
from science.al_ghaffar_iterative_forgiveness.al_ghaffar_iterative_forgiveness import AlGhaffarIterativeForgiveness


class TestAlGhaffarIterativeForgiveness:

    @pytest.fixture
    def model(self):
        return AlGhaffarIterativeForgiveness()

    def test_initialization(self, model):
        assert model.model_id == "QSM-584"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("p_e" in s or "error" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("initial_error", "final_error", "trajectory", "converged", "forgiveness_ratio"):
            assert key in result

    def test_error_decreases(self, model):
        result = model.compute({"channel_error": 0.3, "n_iterations": 15, "d_c": 4})
        assert result["final_error"] < result["initial_error"]

    def test_zero_error_stays_zero(self, model):
        result = model.compute({"channel_error": 0.0, "n_iterations": 5})
        assert result["final_error"] < 1e-12

    def test_trajectory_length(self, model):
        result = model.compute({"channel_error": 0.3, "n_iterations": 5})
        assert len(result["trajectory"]) == 6  # initial + 5

    def test_forgiveness_ratio_positive(self, model):
        result = model.compute({"channel_error": 0.3, "n_iterations": 10, "d_c": 3})
        assert result["forgiveness_ratio"] > 0

    def test_more_iterations_lower_error(self, model):
        r1 = model.compute({"channel_error": 0.3, "n_iterations": 5, "d_c": 4})
        r2 = model.compute({"channel_error": 0.3, "n_iterations": 20, "d_c": 4})
        assert r2["final_error"] <= r1["final_error"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
