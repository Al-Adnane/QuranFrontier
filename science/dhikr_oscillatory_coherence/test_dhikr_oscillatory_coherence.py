#!/usr/bin/env python3
"""Tests for DhikrOscilatoryCoherence (QSM-014)."""
import math
import pytest
from science.dhikr_oscillatory_coherence.dhikr_oscillatory_coherence import DhikrOscilatoryCoherence


class TestDhikrOscilatoryCoherence:

    @pytest.fixture
    def model(self):
        return DhikrOscilatoryCoherence()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-014"
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"
        assert "Kuramoto" in model.framework

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert any("Kuramoto" in s for s in structures)
        assert any("order parameter" in s.lower() or "r " in s for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert any("theta" in eq or "omega" in eq for eq in equations)
        assert any("sin" in eq for eq in equations)

    def test_compute_default(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "order_parameter" in result
        assert "synchrony_index" in result
        assert "coherence_time" in result

    def test_order_parameter_bounds(self, model):
        result = model.compute({
            "oscillators": [
                {"frequency": 1.0, "phase": 0.0},
                {"frequency": 1.1, "phase": 1.0},
                {"frequency": 0.9, "phase": 2.0},
            ],
            "coupling_strength": 2.0,
        })
        assert 0.0 <= result["order_parameter"] <= 1.0

    def test_synchrony_index_equals_r_squared(self, model):
        result = model.compute({
            "coupling_strength": 3.0,
            "simulation_time": 5.0,
        })
        r = result["order_parameter"]
        si = result["synchrony_index"]
        assert abs(si - r ** 2) < 0.01

    def test_high_coupling_more_synchrony(self, model):
        """Higher coupling should produce more synchrony."""
        oscillators = [
            {"frequency": 1.0, "phase": 0.0},
            {"frequency": 1.3, "phase": 1.0},
            {"frequency": 0.7, "phase": 2.5},
        ]
        r_low = model.compute({
            "oscillators": oscillators,
            "coupling_strength": 0.01,
            "simulation_time": 5.0,
        })["order_parameter"]
        r_high = model.compute({
            "oscillators": oscillators,
            "coupling_strength": 10.0,
            "simulation_time": 10.0,
        })["order_parameter"]
        assert r_high >= r_low

    def test_identical_phases_full_synchrony(self, model):
        """All oscillators at same phase with any coupling = order_parameter ~ 1."""
        result = model.compute({
            "oscillators": [
                {"frequency": 1.0, "phase": 0.0},
                {"frequency": 1.0, "phase": 0.0},
                {"frequency": 1.0, "phase": 0.0},
            ],
            "coupling_strength": 1.0,
            "simulation_time": 1.0,
        })
        assert result["order_parameter"] > 0.9

    def test_n_oscillators_tracked(self, model):
        oscillators = [{"frequency": 1.0, "phase": float(i)} for i in range(6)]
        result = model.compute({"oscillators": oscillators})
        assert result["n_oscillators"] == 6

    def test_dhikr_score_equals_order_parameter(self, model):
        result = model.compute({})
        assert result["dhikr_score"] == result["order_parameter"]

    def test_verse_reference_present(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "13:28" in result["verse_reference"]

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

    def test_final_phases_present(self, model):
        result = model.compute({
            "oscillators": [{"frequency": 1.0, "phase": 0.0}] * 3,
        })
        assert "final_phases" in result
        assert len(result["final_phases"]) == 3
