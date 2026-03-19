#!/usr/bin/env python3
"""Tests for MustaqimPathOptimization (QSM-550)."""
import math
import pytest
from science.mustaqim_path_optimization.mustaqim_path_optimization import MustaqimPathOptimization


class TestMustaqimPathOptimization:

    @pytest.fixture
    def model(self):
        return MustaqimPathOptimization()

    def test_initialization(self, model):
        assert model.model_id == "QSM-550"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures_count(self, model):
        assert len(model.get_mathematical_structures()) >= 3

    def test_key_equations_count(self, model):
        assert len(model.get_key_equations()) >= 2

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("final_state", "total_cost", "path_length", "converged", "optimal_gain"):
            assert key in result

    def test_converges_to_target(self, model):
        result = model.compute({"x0": 2.0, "x_target": 0.0, "rho": 1.0, "dt": 0.1, "n_steps": 100})
        assert result["converged"] is True

    def test_zero_cost_at_target(self, model):
        result = model.compute({"x0": 0.0, "x_target": 0.0, "rho": 1.0, "n_steps": 5})
        assert result["total_cost"] < 1e-9

    def test_optimal_gain_positive(self, model):
        result = model.compute({"rho": 4.0})
        assert abs(result["optimal_gain"] - 0.5) < 1e-9

    def test_higher_rho_lower_gain(self, model):
        r1 = model.compute({"rho": 1.0})
        r2 = model.compute({"rho": 4.0})
        assert r2["optimal_gain"] < r1["optimal_gain"]

    def test_path_length_positive(self, model):
        result = model.compute({"x0": 1.0, "x_target": 0.0, "n_steps": 5})
        assert result["path_length"] > 0

    def test_total_cost_positive(self, model):
        result = model.compute({"x0": 1.0, "x_target": 0.0, "n_steps": 5})
        assert result["total_cost"] > 0

    def test_more_steps_better_convergence(self, model):
        r_few = model.compute({"x0": 5.0, "x_target": 0.0, "rho": 1.0, "n_steps": 5})
        r_many = model.compute({"x0": 5.0, "x_target": 0.0, "rho": 1.0, "n_steps": 100})
        assert abs(r_many["final_state"]) < abs(r_few["final_state"])

    def test_default_inputs(self, model):
        result = model.compute({})
        assert isinstance(result["converged"], bool)

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-550"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
