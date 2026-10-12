#!/usr/bin/env python3
"""Tests for IhsanOptimization (QSM-055)."""
import pytest
from research.science.unclassified.ihsan_optimization.ihsan_optimization import IhsanOptimization


class TestIhsanOptimization:

    @pytest.fixture
    def model(self):
        return IhsanOptimization()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-055"
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"
        assert "Pareto" in model.framework

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert any("Pareto" in s for s in structures)
        assert any("utopia" in s.lower() or "Utopia" in s for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert any("dom" in eq or "dominan" in eq.lower() for eq in equations)

    def test_compute_default(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "pareto_front" in result
        assert "ihsan_score" in result
        assert "dominated_count" in result

    def test_compute_with_solutions(self, model):
        result = model.compute({
            "solutions": [
                {"objectives": [0.9, 0.2]},
                {"objectives": [0.5, 0.8]},
                {"objectives": [0.3, 0.3]},
            ]
        })
        assert isinstance(result["pareto_front"], list)
        assert result["dominated_count"] >= 0
        assert 0.0 <= result["ihsan_score"] <= 1.0

    def test_dominated_solution_excluded(self, model):
        """[0.9,0.9] dominates [0.5,0.5]; the latter must not be on Pareto front."""
        result = model.compute({"solutions": [
            {"objectives": [0.9, 0.9]},
            {"objectives": [0.5, 0.5]},
        ]})
        assert 0 in result["pareto_front"]
        assert 1 not in result["pareto_front"]

    def test_non_dominated_solutions_included(self, model):
        """Trade-off solutions should both be on Pareto front."""
        result = model.compute({"solutions": [
            {"objectives": [0.9, 0.1]},
            {"objectives": [0.1, 0.9]},
        ]})
        assert 0 in result["pareto_front"]
        assert 1 in result["pareto_front"]

    def test_single_solution_is_pareto_front(self, model):
        result = model.compute({"solutions": [{"objectives": [0.6, 0.6]}]})
        assert result["pareto_front"] == [0]

    def test_solution_scores_bounds(self, model):
        result = model.compute({
            "solutions": [{"objectives": [0.3, 0.7]}, {"objectives": [0.8, 0.2]}]
        })
        for score in result["solution_scores"]:
            assert 0.0 <= score <= 1.0

    def test_utopia_geq_all_solutions(self, model):
        result = model.compute({"solutions": [
            {"objectives": [0.4, 0.7]},
            {"objectives": [0.8, 0.3]},
            {"objectives": [0.6, 0.6]},
        ]})
        utopia = result["utopia_point"]
        assert utopia[0] >= 0.8 - 1e-4
        assert utopia[1] >= 0.7 - 1e-4

    def test_pareto_front_size_plus_dominated_equals_total(self, model):
        result = model.compute({"solutions": [
            {"objectives": [0.9, 0.9]},
            {"objectives": [0.5, 0.5]},
            {"objectives": [0.4, 0.8]},
        ]})
        assert result["pareto_front_size"] + result["dominated_count"] == result["n_solutions"]

    def test_verse_reference_present(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "2:195" in result["verse_reference"] or "16:90" in result["verse_reference"]

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0
        assert all(c["passed"] for c in result["checks"])

    def test_non_dict_input_handled(self, model):
        result = model.compute(None)
        assert isinstance(result, dict)
