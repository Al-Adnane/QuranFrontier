#!/usr/bin/env python3
"""Tests for SadOptimizationKingdom (QSM-338)."""
import pytest
from science.sad_optimization_kingdom.sad_optimization_kingdom import SadOptimizationKingdom


class TestSadOptimizationKingdom:

    @pytest.fixture
    def model(self):
        return SadOptimizationKingdom()

    def test_initialization(self, model):
        assert model.model_id == "QSM-338"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Welfare" in s or "welfare" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"resources": [100.0], "demands": [1.0, 2.0, 3.0], "constraints": []})
        for key in ("allocation", "welfare", "fairness", "sad_score"):
            assert key in result

    def test_allocation_sums_to_resources(self, model):
        result = model.compute({"resources": [60.0], "demands": [1.0, 2.0, 3.0]})
        assert abs(sum(result["allocation"]) - 60.0) < 1e-6

    def test_fairness_in_range(self, model):
        result = model.compute({"resources": [100.0], "demands": [1.0, 1.0, 1.0]})
        assert 0.0 <= result["fairness"] <= 1.0 + 1e-9

    def test_welfare_positive(self, model):
        result = model.compute({"resources": [100.0], "demands": [1.0, 2.0]})
        assert result["welfare"] > 0

    def test_sad_score_range(self, model):
        result = model.compute({"resources": [100.0], "demands": [1.0, 2.0, 3.0]})
        assert 0.0 <= result["sad_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-338"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_equal_demands_equal_allocation(self, model):
        result = model.compute({"resources": [90.0], "demands": [1.0, 1.0, 1.0]})
        alloc = result["allocation"]
        assert abs(alloc[0] - alloc[1]) < 1e-9
        assert abs(alloc[1] - alloc[2]) < 1e-9

    def test_constraints_limit_allocation(self, model):
        result = model.compute({"resources": [100.0], "demands": [1.0, 1.0], "constraints": [10.0, 100.0]})
        assert result["allocation"][0] <= 10.0 + 1e-9
