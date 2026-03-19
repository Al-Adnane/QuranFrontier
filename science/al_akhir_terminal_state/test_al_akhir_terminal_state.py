#!/usr/bin/env python3
"""Tests for AlAkhirTerminalState (QSM-600)."""
import math
import pytest
from science.al_akhir_terminal_state.al_akhir_terminal_state import AlAkhirTerminalState


class TestAlAkhirTerminalState:

    @pytest.fixture
    def model(self):
        return AlAkhirTerminalState()

    def test_initialization(self, model):
        assert model.model_id == "QSM-600"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"x_0": 10.0, "x_akhir": 0.0, "lam": 1.0, "t": 5.0})
        for key in ("x_t", "x_akhir", "distance_to_akhir", "convergence_frac", "has_converged"):
            assert key in result

    def test_initial_condition(self, model):
        result = model.compute({"x_0": 5.0, "x_akhir": 0.0, "lam": 1.0, "t": 0.0})
        assert abs(result["x_t"] - 5.0) < 1e-10

    def test_convergence_at_large_t(self, model):
        result = model.compute({"x_0": 100.0, "x_akhir": 0.0, "lam": 2.0, "t": 50.0})
        assert result["has_converged"] is True

    def test_distance_decreasing(self, model):
        r1 = model.compute({"x_0": 10.0, "x_akhir": 0.0, "lam": 1.0, "t": 1.0})
        r2 = model.compute({"x_0": 10.0, "x_akhir": 0.0, "lam": 1.0, "t": 3.0})
        assert r2["distance_to_akhir"] < r1["distance_to_akhir"]

    def test_convergence_frac_range(self, model):
        result = model.compute({"x_0": 10.0, "x_akhir": 0.0, "lam": 1.0, "t": 2.0})
        assert 0.0 <= result["convergence_frac"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
