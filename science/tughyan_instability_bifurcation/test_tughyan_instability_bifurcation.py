#!/usr/bin/env python3
"""Tests for TughyanInstabilityBifurcation (QSM-549)."""
import pytest
from science.tughyan_instability_bifurcation.tughyan_instability_bifurcation import (
    TughyanInstabilityBifurcation,
)


class TestTughyanInstabilityBifurcation:

    @pytest.fixture
    def model(self):
        return TughyanInstabilityBifurcation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-549"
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
        for key in ("dxdt", "x_next", "excess_ratio", "is_tughyan", "stability"):
            assert key in result

    def test_below_K_grows(self, model):
        result = model.compute({"x": 0.5, "r": 1.0, "K": 1.0})
        assert result["dxdt"] > 0

    def test_above_K_declines(self, model):
        result = model.compute({"x": 2.0, "r": 1.0, "K": 1.0})
        assert result["dxdt"] < 0

    def test_at_K_equilibrium(self, model):
        result = model.compute({"x": 1.0, "r": 1.0, "K": 1.0})
        assert abs(result["dxdt"]) < 1e-9

    def test_tughyan_flag_above_threshold(self, model):
        result = model.compute({"x": 5.0, "r": 1.0, "K": 1.0})
        assert result["is_tughyan"] is True

    def test_no_tughyan_below_threshold(self, model):
        result = model.compute({"x": 0.5, "r": 1.0, "K": 1.0})
        assert result["is_tughyan"] is False

    def test_excess_ratio_formula(self, model):
        result = model.compute({"x": 2.0, "r": 1.0, "K": 1.0})
        assert abs(result["excess_ratio"] - 1.0) < 1e-9

    def test_stability_above_K_half(self, model):
        result = model.compute({"x": 0.6, "r": 1.0, "K": 1.0})
        assert result["stability"] == "stable"

    def test_x_next_nonneg(self, model):
        result = model.compute({})
        assert result["x_next"] >= 0

    def test_default_inputs_tughyan(self, model):
        result = model.compute({})
        assert result["is_tughyan"] is True  # default x=1.5, K=1.0

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-549"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
