#!/usr/bin/env python3
"""Tests for AsbabIfkDefamationProbability (QSM-749)."""
import pytest
from science.asbab_ifk_defamation_probability.asbab_ifk_defamation_probability import (
    AsbabIfkDefamationProbability,
)


class TestAsbabIfkDefamationProbability:

    @pytest.fixture
    def model(self):
        return AsbabIfkDefamationProbability()

    def test_initialization(self, model):
        assert model.model_id == "QSM-749"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "النور" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"prior_reputation": 0.9, "witnesses": 2, "divine_testimony": True})
        for key in ("guilt_probability", "innocence_probability", "bayesian_update", "revelation_effect"):
            assert key in result

    def test_divine_testimony_clears_guilt(self, model):
        result = model.compute({"divine_testimony": True})
        assert result["guilt_probability"] == 0.0

    def test_divine_testimony_full_innocence(self, model):
        result = model.compute({"divine_testimony": True})
        assert result["innocence_probability"] == 1.0

    def test_probabilities_sum_one(self, model):
        result = model.compute({"prior_reputation": 0.7, "witnesses": 3, "divine_testimony": False})
        assert abs(result["guilt_probability"] + result["innocence_probability"] - 1.0) < 1e-9

    def test_revelation_effect_positive_with_divine(self, model):
        result = model.compute({"prior_reputation": 0.8, "divine_testimony": True})
        assert result["revelation_effect"] > 0.0

    def test_revelation_effect_zero_without_divine(self, model):
        result = model.compute({"prior_reputation": 0.8, "witnesses": 2, "divine_testimony": False})
        assert result["revelation_effect"] == 0.0

    def test_innocence_probability_range(self, model):
        result = model.compute({"prior_reputation": 0.5, "witnesses": 1, "divine_testimony": False})
        assert 0.0 <= result["innocence_probability"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True
