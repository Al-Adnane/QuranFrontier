#!/usr/bin/env python3
"""Tests for TopologicalQftHajj (QSM-094)."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
import pytest
from science.topological_qft_hajj.topological_qft_hajj import TopologicalQftHajj


class TestTopologicalQftHajj:

    @pytest.fixture
    def model(self):
        return TopologicalQftHajj()

    def test_initialization(self, model):
        assert model.model_id == "QSM-094"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"tawaf_rounds": 7, "sa_i_rounds": 7})
        for key in ("topological_invariant", "winding_number", "ritual_completeness"):
            assert key in result

    def test_canonical_invariant(self, model):
        result = model.compute({"tawaf_rounds": 7, "sa_i_rounds": 7})
        assert result["topological_invariant"] == 49

    def test_canonical_completeness(self, model):
        result = model.compute({"tawaf_rounds": 7, "sa_i_rounds": 7})
        assert abs(result["ritual_completeness"] - 1.0) < 1e-9

    def test_zero_rounds(self, model):
        result = model.compute({"tawaf_rounds": 0, "sa_i_rounds": 0})
        assert result["topological_invariant"] == 0
        assert result["ritual_completeness"] == 0.0

    def test_partial_tawaf(self, model):
        result = model.compute({"tawaf_rounds": 3, "sa_i_rounds": 7})
        assert result["ritual_completeness"] < 1.0

    def test_winding_equals_tawaf(self, model):
        result = model.compute({"tawaf_rounds": 5, "sa_i_rounds": 7})
        assert result["winding_number"] == 5

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["topological_invariant"] == 49

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks(self, model):
        result = model.verify()
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
