#!/usr/bin/env python3
"""Tests for WaraRobustOptimization (QSM-438)."""
import pytest
from science.wara_robust_optimization.wara_robust_optimization import WaraRobustOptimization


class TestWaraRobustOptimization:

    @pytest.fixture
    def model(self):
        return WaraRobustOptimization()

    def test_initialization(self, model):
        assert model.model_id == "QSM-438"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("robust" in s.lower() or "minimax" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({
            "certain_values": [0.8, 0.6, 0.9],
            "doubtful_values": [1.2, 0.4, 1.5],
            "uncertainty": 0.1,
        })
        for key in ("wara_choice", "certain_value", "regret", "robustness", "wara_score"):
            assert key in result

    def test_equal_options_zero_regret(self, model):
        result = model.compute({
            "certain_values": [0.5, 0.5, 0.5],
            "doubtful_values": [0.3, 0.3, 0.3],
            "uncertainty": 0.1,
        })
        assert result["regret"] == 0.0

    def test_best_option_chosen(self, model):
        result = model.compute({
            "certain_values": [0.5, 0.9],
            "doubtful_values": [0.3, 0.6],
            "uncertainty": 0.05,
        })
        assert result["wara_choice"] == 1

    def test_wara_score_range(self, model):
        result = model.compute({
            "certain_values": [0.7, 0.4, 0.6],
            "doubtful_values": [0.9, 0.2, 0.8],
            "uncertainty": 0.15,
        })
        assert 0.0 <= result["wara_score"] <= 1.0

    def test_robustness_range(self, model):
        result = model.compute({
            "certain_values": [0.6, 0.8, 0.5],
            "uncertainty": 0.2,
        })
        assert 0.0 <= result["robustness"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-438"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Hadith" in model.islamic_source

    def test_single_option(self, model):
        result = model.compute({"certain_values": [0.7], "uncertainty": 0.1})
        assert result["wara_choice"] == 0
