#!/usr/bin/env python3
"""Tests for BalaghaMuwazanaBalanceSymmetry (QSM-799)."""
import pytest
from science.balagha_muwazana_balance_symmetry.balagha_muwazana_balance_symmetry import (
    BalaghaMuwazanaBalanceSymmetry,
)


class TestBalaghaMuwazanaBalanceSymmetry:

    @pytest.fixture
    def model(self):
        return BalaghaMuwazanaBalanceSymmetry()

    def test_initialization(self, model):
        assert model.model_id == "QSM-799"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الموازنة" in model.islamic_source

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
        result = model.compute({"clause_a_structure": ["N", "V"], "clause_b_structure": ["N", "V"]})
        for key in ("balance_score", "syntactic_parallelism", "phonetic_balance", "overall_muwazana"):
            assert key in result

    def test_identical_clauses_perfect_balance(self, model):
        result = model.compute({
            "clause_a_structure": ["N", "V", "Adj"],
            "clause_b_structure": ["N", "V", "Adj"],
        })
        assert result["balance_score"] == 1.0

    def test_identical_clauses_perfect_parallelism(self, model):
        result = model.compute({
            "clause_a_structure": ["N", "V", "Adj"],
            "clause_b_structure": ["N", "V", "Adj"],
        })
        assert result["syntactic_parallelism"] == 1.0

    def test_different_lengths_reduce_balance(self, model):
        result = model.compute({
            "clause_a_structure": ["N"],
            "clause_b_structure": ["N", "V", "Adj", "P", "N"],
        })
        assert result["balance_score"] < 1.0

    def test_no_matches_zero_parallelism(self, model):
        result = model.compute({
            "clause_a_structure": ["N", "V"],
            "clause_b_structure": ["Adj", "P"],
        })
        assert result["syntactic_parallelism"] == 0.0

    def test_overall_muwazana_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["overall_muwazana"] <= 1.0

    def test_overall_muwazana_formula(self, model):
        result = model.compute({
            "clause_a_structure": ["N", "V"],
            "clause_b_structure": ["N", "V"],
        })
        expected = (result["balance_score"] + result["syntactic_parallelism"]) / 2
        assert abs(result["overall_muwazana"] - expected) < 1e-6

    def test_phonetic_balance_range(self, model):
        result = model.compute({
            "clause_a_structure": ["N", "V"],
            "clause_b_structure": ["N", "A"],
        })
        assert 0.0 <= result["phonetic_balance"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
