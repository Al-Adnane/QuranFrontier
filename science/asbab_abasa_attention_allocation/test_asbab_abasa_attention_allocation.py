#!/usr/bin/env python3
"""Tests for AsbabAbasaAttentionAllocation (QSM-753)."""
import pytest
from science.asbab_abasa_attention_allocation.asbab_abasa_attention_allocation import (
    AsbabAbasaAttentionAllocation,
)


class TestAsbabAbasaAttentionAllocation:

    @pytest.fixture
    def model(self):
        return AsbabAbasaAttentionAllocation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-753"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "عبس" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"rich_receptivity": 0.2, "poor_receptivity": 0.9})
        for key in ("optimal_allocation", "expected_value", "attention_to_poor",
                    "divine_correction_direction"):
            assert key in result

    def test_poor_gets_more_time_when_higher_receptivity(self, model):
        result = model.compute({"rich_receptivity": 0.2, "poor_receptivity": 0.9})
        assert result["optimal_allocation"]["poor"] > result["optimal_allocation"]["rich"]

    def test_time_budget_conserved(self, model):
        result = model.compute({"rich_receptivity": 0.3, "poor_receptivity": 0.7,
                                "time_budget": 1.0})
        total = result["optimal_allocation"]["rich"] + result["optimal_allocation"]["poor"]
        assert abs(total - 1.0) < 1e-9

    def test_divine_correction_direction(self, model):
        result = model.compute({})
        assert result["divine_correction_direction"] == "toward_the_sincere_poor"

    def test_expected_value_positive(self, model):
        result = model.compute({"rich_receptivity": 0.2, "poor_receptivity": 0.9})
        assert result["expected_value"] > 0.0

    def test_attention_to_poor_equals_allocation(self, model):
        result = model.compute({"rich_receptivity": 0.3, "poor_receptivity": 0.7})
        assert abs(result["attention_to_poor"] - result["optimal_allocation"]["poor"]) < 1e-9

    def test_equal_receptivity_equal_time(self, model):
        result = model.compute({"rich_receptivity": 0.5, "poor_receptivity": 0.5,
                                "time_budget": 2.0})
        assert abs(result["optimal_allocation"]["rich"] - result["optimal_allocation"]["poor"]) < 1e-9

    def test_verify(self, model):
        assert model.verify()["valid"] is True
