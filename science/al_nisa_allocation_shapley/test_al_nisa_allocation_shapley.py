#!/usr/bin/env python3
"""Tests for AlNisaAllocationShapley (QSM-304)."""
import pytest
from science.al_nisa_allocation_shapley.al_nisa_allocation_shapley import AlNisaAllocationShapley


class TestAlNisaAllocationShapley:

    @pytest.fixture
    def model(self):
        return AlNisaAllocationShapley()

    @pytest.fixture
    def symmetric_game(self):
        return {
            "players": ["A", "B", "C"],
            "characteristic_function": {
                "['A']": 1.0, "['B']": 1.0, "['C']": 1.0,
                "['A', 'B']": 2.0, "['A', 'C']": 2.0, "['B', 'C']": 2.0,
                "['A', 'B', 'C']": 3.0,
            }
        }

    def test_initialization(self, model):
        assert model.model_id == "QSM-304"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Shapley" in s or "shapley" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("shapley_values", "total_allocated", "fairness_index", "nisa_score"):
            assert key in result

    def test_efficiency(self, model, symmetric_game):
        result = model.compute(symmetric_game)
        assert abs(result["total_allocated"] - 3.0) < 1e-9

    def test_symmetry(self, model, symmetric_game):
        result = model.compute(symmetric_game)
        sv = result["shapley_values"]
        assert abs(sv["A"] - sv["B"]) < 1e-9
        assert abs(sv["B"] - sv["C"]) < 1e-9

    def test_fairness_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["fairness_index"] <= 1.0

    def test_nisa_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["nisa_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-304"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_shapley_values_dict(self, model):
        result = model.compute({"players": ["X", "Y"]})
        assert isinstance(result["shapley_values"], dict)
        assert "X" in result["shapley_values"]
        assert "Y" in result["shapley_values"]

    def test_total_allocated_nonneg(self, model):
        result = model.compute({})
        assert result["total_allocated"] >= 0
