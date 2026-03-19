#!/usr/bin/env python3
"""Tests for AlSaffFormationTheory (QSM-361)."""
import math
import pytest
from science.al_saff_formation_theory.al_saff_formation_theory import AlSaffFormationTheory


class TestAlSaffFormationTheory:

    @pytest.fixture
    def model(self):
        return AlSaffFormationTheory()

    def test_initialization(self, model):
        assert model.model_id == "QSM-361"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("compactness" in e for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_units": 16, "formation_type": "square", "spacing": 1.0})
        for key in ("coverage_area", "perimeter", "compactness", "saff_score"):
            assert key in result

    def test_circle_compactness_near_one(self, model):
        result = model.compute({"n_units": 1000, "formation_type": "circle", "spacing": 1.0})
        assert result["compactness"] > 0.9

    def test_line_low_compactness(self, model):
        result = model.compute({"n_units": 100, "formation_type": "line", "spacing": 1.0})
        assert result["compactness"] < 1.0

    def test_coverage_area_positive(self, model):
        for ft in ("line", "square", "circle"):
            result = model.compute({"n_units": 9, "formation_type": ft, "spacing": 2.0})
            assert result["coverage_area"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-361"
