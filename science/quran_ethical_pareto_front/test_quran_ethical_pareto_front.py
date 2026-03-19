#!/usr/bin/env python3
"""Tests for QuranEthicalParetoFront (QSM-525)."""
import math
import pytest
from science.quran_ethical_pareto_front.quran_ethical_pareto_front import (
    QuranEthicalParetoFront,
)


class TestQuranEthicalParetoFront:

    @pytest.fixture
    def model(self):
        return QuranEthicalParetoFront()

    @pytest.fixture
    def default_inputs(self):
        return {
            "decisions": [
                {"adl": 0.8, "ihsan": 0.6, "rahmah": 0.4},
                {"adl": 0.5, "ihsan": 0.9, "rahmah": 0.7},
                {"adl": 0.9, "ihsan": 0.3, "rahmah": 0.2},
            ],
            "weights": [0.4, 0.3, 0.3],
        }

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-525"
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
        assert any("Pareto" in s or "pareto" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("objectives", "n_decisions", "pareto_front_indices",
                    "pareto_front_decisions", "pareto_front_size",
                    "weighted_scores", "best_weighted_index", "best_weighted_decision",
                    "utopia_point", "compromise_distances", "best_compromise_index",
                    "best_compromise_decision", "weights_used", "ethical_balance_score"):
            assert key in result, f"Missing key: {key}"

    def test_n_decisions_correct(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["n_decisions"] == 3

    def test_pareto_front_non_empty(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["pareto_front_size"] > 0

    def test_pareto_front_indices_valid(self, model, default_inputs):
        result = model.compute(default_inputs)
        n = result["n_decisions"]
        for idx in result["pareto_front_indices"]:
            assert 0 <= idx < n

    def test_weights_normalized(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert abs(sum(result["weights_used"]) - 1.0) < 1e-9

    def test_weighted_scores_count(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert len(result["weighted_scores"]) == result["n_decisions"]

    def test_best_weighted_is_maximum(self, model, default_inputs):
        result = model.compute(default_inputs)
        best_score = result["weighted_scores"][result["best_weighted_index"]]
        assert best_score == max(result["weighted_scores"])

    def test_utopia_point_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for obj in ["adl", "ihsan", "rahmah"]:
            assert obj in result["utopia_point"]

    def test_utopia_is_max_per_objective(self, model, default_inputs):
        result = model.compute(default_inputs)
        decisions = default_inputs["decisions"]
        for obj in ["adl", "ihsan", "rahmah"]:
            expected_max = max(d[obj] for d in decisions)
            assert abs(result["utopia_point"][obj] - expected_max) < 1e-9

    def test_compromise_distances_count(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert len(result["compromise_distances"]) == result["n_decisions"]

    def test_compromise_is_nearest_utopia(self, model, default_inputs):
        result = model.compute(default_inputs)
        min_dist = min(result["compromise_distances"])
        best_dist = result["compromise_distances"][result["best_compromise_index"]]
        assert abs(best_dist - min_dist) < 1e-9

    def test_ethical_balance_score_range(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert 0.0 <= result["ethical_balance_score"] <= 1.0

    def test_dominance_pure(self, model):
        # Decision that dominates all others should be sole Pareto member
        result = model.compute({
            "decisions": [
                {"adl": 1.0, "ihsan": 1.0, "rahmah": 1.0},  # dominates all
                {"adl": 0.5, "ihsan": 0.5, "rahmah": 0.5},
                {"adl": 0.3, "ihsan": 0.8, "rahmah": 0.2},
            ],
            "weights": [1.0 / 3, 1.0 / 3, 1.0 / 3],
        })
        assert result["pareto_front_indices"] == [0]

    def test_non_dominated_set(self, model):
        # All decisions non-dominated (each best in one objective)
        result = model.compute({
            "decisions": [
                {"adl": 1.0, "ihsan": 0.0, "rahmah": 0.0},
                {"adl": 0.0, "ihsan": 1.0, "rahmah": 0.0},
                {"adl": 0.0, "ihsan": 0.0, "rahmah": 1.0},
            ],
            "weights": [1.0 / 3, 1.0 / 3, 1.0 / 3],
        })
        assert result["pareto_front_size"] == 3

    def test_single_decision(self, model):
        result = model.compute({
            "decisions": [{"adl": 0.7, "ihsan": 0.8, "rahmah": 0.6}],
            "weights": [0.4, 0.3, 0.3],
        })
        assert result["n_decisions"] == 1
        assert result["pareto_front_size"] == 1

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
        assert result["model_id"] == "QSM-525"
