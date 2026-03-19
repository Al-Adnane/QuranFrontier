#!/usr/bin/env python3
"""Tests for BalaghaMuqabalaParallelAntithesis (QSM-789)."""
import pytest
from science.balagha_muqabala_parallel_antithesis.balagha_muqabala_parallel_antithesis import (
    BalaghaMuqabalaParallelAntithesis,
)


class TestBalaghaMuqabalaParallelAntithesis:

    @pytest.fixture
    def model(self):
        return BalaghaMuqabalaParallelAntithesis()

    def test_initialization(self, model):
        assert model.model_id == "QSM-789"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "المقابلة" in model.islamic_source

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
        result = model.compute({"positive_terms": ["light"], "negative_terms": ["dark"]})
        for key in ("balance_score", "opposition_pairs", "structural_symmetry", "n_pairs"):
            assert key in result

    def test_equal_lists_symmetry_one(self, model):
        result = model.compute({
            "positive_terms": ["light", "mercy"],
            "negative_terms": ["darkness", "punishment"]
        })
        assert result["structural_symmetry"] == 1.0

    def test_n_pairs_min_of_lengths(self, model):
        result = model.compute({
            "positive_terms": ["a", "b", "c"],
            "negative_terms": ["x", "y"]
        })
        assert result["n_pairs"] == 2

    def test_balance_score_range(self, model):
        result = model.compute({
            "positive_terms": ["a", "b", "c"],
            "negative_terms": ["x"]
        })
        assert 0.0 < result["balance_score"] <= 1.0

    def test_unequal_lists_reduce_symmetry(self, model):
        result = model.compute({
            "positive_terms": ["light", "mercy", "peace"],
            "negative_terms": ["darkness"]
        })
        assert result["structural_symmetry"] < 1.0

    def test_opposition_pairs_is_list(self, model):
        result = model.compute({
            "positive_terms": ["a"],
            "negative_terms": ["b"]
        })
        assert isinstance(result["opposition_pairs"], list)

    def test_opposition_pairs_count(self, model):
        result = model.compute({
            "positive_terms": ["light", "mercy"],
            "negative_terms": ["dark", "wrath"]
        })
        assert len(result["opposition_pairs"]) == 2

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
