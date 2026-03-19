#!/usr/bin/env python3
"""Tests for JidalDisputationGameDynamics (QSM-542)."""
import pytest
from science.jidal_disputation_game_dynamics.jidal_disputation_game_dynamics import (
    JidalDisputationGameDynamics,
)


class TestJidalDisputationGameDynamics:

    @pytest.fixture
    def model(self):
        return JidalDisputationGameDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-542"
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
        for key in ("x_next", "f_truth", "f_sophistry", "f_avg", "dxdt", "truth_dominates"):
            assert key in result

    def test_x_next_in_range(self, model):
        result = model.compute({"x": 0.5})
        assert 0.0 <= result["x_next"] <= 1.0

    def test_zero_population_no_dynamics(self, model):
        result = model.compute({"x": 0.0})
        assert abs(result["dxdt"]) < 1e-9

    def test_truth_dominant_payoff(self, model):
        result = model.compute({"x": 0.5, "a": 5.0, "b": 3.0, "c": 1.0, "d": 0.0})
        assert result["truth_dominates"] is True

    def test_f_avg_between_strategies(self, model):
        result = model.compute({"x": 0.5, "a": 3.0, "b": 1.0, "c": 2.0, "d": 0.0})
        lo = min(result["f_truth"], result["f_sophistry"])
        hi = max(result["f_truth"], result["f_sophistry"])
        assert lo <= result["f_avg"] <= hi + 1e-9

    def test_pure_truth_boundary(self, model):
        result = model.compute({"x": 1.0, "a": 3.0, "b": 1.0, "c": 2.0, "d": 0.0})
        assert abs(result["x_next"] - 1.0) < 1e-6

    def test_dxdt_positive_when_truth_above_avg(self, model):
        result = model.compute({"x": 0.3, "a": 4.0, "b": 2.0, "c": 1.0, "d": 0.0})
        if result["truth_dominates"]:
            assert result["dxdt"] >= 0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert isinstance(result["truth_dominates"], bool)

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-542"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
