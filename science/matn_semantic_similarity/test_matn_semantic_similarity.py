#!/usr/bin/env python3
"""Tests for MatnSemanticSimilarity (QSM-448)."""
import pytest
from science.matn_semantic_similarity.matn_semantic_similarity import MatnSemanticSimilarity


class TestMatnSemanticSimilarity:

    @pytest.fixture
    def model(self):
        return MatnSemanticSimilarity()

    def test_initialization(self, model):
        assert model.model_id == "QSM-448"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("cosine" in s.lower() or "similarity" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"hadith_texts": ["pray five times", "give charity"]})
        for key in ("similarity_matrix", "avg_similarity", "outlier_indices", "matn_score"):
            assert key in result

    def test_identical_texts_max_similarity(self, model):
        result = model.compute({"hadith_texts": ["the prayer is the pillar"] * 3})
        assert abs(result["matn_score"] - 1.0) < 1e-9

    def test_different_texts_low_similarity(self, model):
        result = model.compute({"hadith_texts": ["aaaaaa", "bbbbbb", "cccccc"]})
        assert result["matn_score"] < 0.5

    def test_similarity_matrix_shape(self, model):
        texts = ["text one", "text two", "text three"]
        result = model.compute({"hadith_texts": texts})
        n = len(texts)
        assert len(result["similarity_matrix"]) == n
        assert all(len(row) == n for row in result["similarity_matrix"])

    def test_similarity_diagonal_is_one(self, model):
        result = model.compute({"hadith_texts": ["abc", "def", "ghi"]})
        for i in range(3):
            assert abs(result["similarity_matrix"][i][i] - 1.0) < 1e-9

    def test_matn_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["matn_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-448"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Hadith" in model.islamic_source
