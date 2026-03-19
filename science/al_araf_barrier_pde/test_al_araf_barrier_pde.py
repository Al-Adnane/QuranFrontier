#!/usr/bin/env python3
"""Tests for AlArafBarrierPde (QSM-307)."""
import pytest
from science.al_araf_barrier_pde.al_araf_barrier_pde import AlArafBarrierPde


class TestAlArafBarrierPde:

    @pytest.fixture
    def model(self):
        return AlArafBarrierPde()

    def test_initialization(self, model):
        assert model.model_id == "QSM-307"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Poisson" in s or "u''" in s or "PDE" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_points": 10, "left_bc": 1.0, "right_bc": 0.0})
        for key in ("solution", "max_value", "barrier_strength", "araf_score"):
            assert key in result

    def test_boundary_conditions(self, model):
        result = model.compute({"n_points": 10, "left_bc": 2.0, "right_bc": 5.0})
        assert abs(result["solution"][0] - 2.0) < 1e-9
        assert abs(result["solution"][-1] - 5.0) < 1e-9

    def test_solution_length(self, model):
        result = model.compute({"n_points": 10})
        assert len(result["solution"]) == 10

    def test_linear_solution_no_source(self, model):
        result = model.compute({"n_points": 5, "left_bc": 0.0, "right_bc": 4.0, "source": 0.0})
        sol = result["solution"]
        # Should be linear: u(i) = 4*i/4 for i=0..4
        for i, v in enumerate(sol):
            expected = i * 4.0 / (len(sol) - 1)
            assert abs(v - expected) < 1e-9, f"Point {i}: {v} != {expected}"

    def test_barrier_strength_positive(self, model):
        result = model.compute({"n_points": 10, "left_bc": 1.0, "right_bc": 0.0})
        assert result["barrier_strength"] > 0

    def test_araf_score_range(self, model):
        result = model.compute({"n_points": 10, "left_bc": 1.0, "right_bc": 0.0})
        assert 0.0 <= result["araf_score"] <= 1.0

    def test_source_term_effect(self, model):
        r0 = model.compute({"n_points": 20, "left_bc": 0.0, "right_bc": 0.0, "source": 0.0})
        rs = model.compute({"n_points": 20, "left_bc": 0.0, "right_bc": 0.0, "source": 10.0})
        assert rs["max_value"] > r0["max_value"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-307"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_minimum_n_points(self, model):
        result = model.compute({"n_points": 2, "left_bc": 0.0, "right_bc": 1.0})
        assert isinstance(result["solution"], list)
        assert len(result["solution"]) >= 2
