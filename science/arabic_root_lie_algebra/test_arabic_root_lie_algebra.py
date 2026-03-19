#!/usr/bin/env python3
"""Tests for ArabicRootLieAlgebra (QSM-221)."""
import math
import pytest
from science.arabic_root_lie_algebra.arabic_root_lie_algebra import ArabicRootLieAlgebra


class TestArabicRootLieAlgebra:

    @pytest.fixture
    def model(self):
        return ArabicRootLieAlgebra()

    def test_initialization(self, model):
        assert model.model_id == "QSM-221"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "root" in model.islamic_source.lower()

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Lie" in s or "bracket" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("dimension" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"root": ["k", "t", "b"]})
        for key in ("n_derivations", "root_vector", "bracket_norm", "algebra_dimension", "root_score"):
            assert key in result

    def test_algebra_dimension_always_3(self, model):
        for root in [["k", "t", "b"], ["d", "r", "s"], ["f", "ʿ", "l"]]:
            r = model.compute({"root": root})
            assert r["algebra_dimension"] == 3

    def test_root_score_range(self, model):
        result = model.compute({"root": ["k", "t", "b"]})
        assert 0.0 <= result["root_score"] < 1.0

    def test_more_patterns_more_derivations(self, model):
        r_few = model.compute({"root": ["k", "t", "b"], "patterns": ["faʿala"]})
        r_many = model.compute({"root": ["k", "t", "b"], "patterns": ["faʿala", "faʿʿala", "afʿala"]})
        assert r_many["n_derivations"] > r_few["n_derivations"]

    def test_root_vector_length(self, model):
        result = model.compute({"root": ["k", "t", "b"]})
        assert len(result["root_vector"]) == 3

    def test_bracket_norm_non_negative(self, model):
        result = model.compute({"root": ["k", "t", "b"]})
        assert result["bracket_norm"] >= 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_default_root_fallback(self, model):
        result = model.compute({})
        assert result["algebra_dimension"] == 3
