#!/usr/bin/env python3
"""Tests for the FurqanDiscriminationManifold module (QSM-086)."""
import pytest
import math
from research.science.unclassified.furqan_discrimination_manifold.furqan_discrimination_manifold import FurqanDiscriminationManifold


class TestFurqanDiscriminationManifold:

    @pytest.fixture
    def model(self):
        return FurqanDiscriminationManifold()

    @pytest.fixture
    def separable_propositions(self):
        return {
            "propositions": [
                {"content": "haqq_1", "features": [0.9, 0.1]},
                {"content": "haqq_2", "features": [0.85, 0.15]},
                {"content": "batil_1", "features": [0.1, 0.9]},
                {"content": "batil_2", "features": [0.15, 0.85]},
            ]
        }

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-086"
        assert model.islamic_source is not None
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert isinstance(structs, list)
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert isinstance(eqs, list)
        assert len(eqs) > 0

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, separable_propositions):
        result = model.compute(separable_propositions)
        assert "truth_scores" in result
        assert "decision_boundary" in result
        assert "furqan_accuracy" in result
        assert "discriminability_index" in result

    def test_truth_scores_range(self, model, separable_propositions):
        result = model.compute(separable_propositions)
        for score in result["truth_scores"]:
            assert 0.0 <= score <= 1.0

    def test_truth_scores_length(self, model, separable_propositions):
        result = model.compute(separable_propositions)
        n_props = len(separable_propositions["propositions"])
        assert len(result["truth_scores"]) == n_props

    def test_furqan_accuracy_range(self, model, separable_propositions):
        result = model.compute(separable_propositions)
        assert 0.0 <= result["furqan_accuracy"] <= 1.0

    def test_discriminability_nonnegative(self, model, separable_propositions):
        result = model.compute(separable_propositions)
        assert result["discriminability_index"] >= 0.0

    def test_higher_truth_score_for_high_features(self, model):
        """Propositions with higher feature values should have higher truth scores."""
        result = model.compute({
            "propositions": [
                {"content": "strong_haqq", "features": [1.0]},
                {"content": "weak_haqq", "features": [0.6]},
                {"content": "batil", "features": [0.1]},
            ]
        })
        # strong_haqq (index 0) should have highest truth score
        scores = result["truth_scores"]
        assert scores[0] > scores[2]

    def test_empty_propositions_defaults(self, model):
        result = model.compute({"propositions": []})
        assert isinstance(result, dict)
        assert len(result["truth_scores"]) > 0

    def test_single_proposition(self, model):
        result = model.compute({
            "propositions": [{"content": "lone", "features": [0.5]}]
        })
        assert isinstance(result, dict)
        assert len(result["truth_scores"]) == 1

    def test_mismatched_feature_lengths(self, model):
        """Feature vectors of different lengths should be padded."""
        result = model.compute({
            "propositions": [
                {"content": "a", "features": [0.8, 0.2, 0.1]},
                {"content": "b", "features": [0.3]},
            ]
        })
        assert isinstance(result, dict)
        assert len(result["truth_scores"]) == 2

    def test_sigmoid_at_zero(self, model):
        assert abs(model._sigmoid(0.0) - 0.5) < 1e-9

    def test_sigmoid_positive(self, model):
        assert model._sigmoid(2.0) > 0.5

    def test_sigmoid_negative(self, model):
        assert model._sigmoid(-2.0) < 0.5

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0

    def test_custom_threshold_config(self):
        custom = FurqanDiscriminationManifold(config={"truth_threshold": 0.6})
        result = custom.compute({
            "propositions": [{"content": "test", "features": [0.7]}]
        })
        assert isinstance(result, dict)
