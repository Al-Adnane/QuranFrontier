#!/usr/bin/env python3
"""Tests for QalamOptimalEncoding (QSM-446)."""
import math
import pytest
from science.qalam_optimal_encoding.qalam_optimal_encoding import QalamOptimalEncoding


class TestQalamOptimalEncoding:

    @pytest.fixture
    def model(self):
        return QalamOptimalEncoding()

    def test_initialization(self, model):
        assert model.model_id == "QSM-446"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("entropy" in s.lower() or "Shannon" in s or "Huffman" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"message": "hello world"})
        for key in ("huffman_tree", "avg_bits", "entropy", "compression_ratio", "qalam_score"):
            assert key in result

    def test_shannon_lower_bound(self, model):
        result = model.compute({"message": "aabbccddee"})
        assert result["avg_bits"] >= result["entropy"] - 1e-9

    def test_uniform_message_zero_entropy(self, model):
        result = model.compute({"message": "aaaaa"})
        assert abs(result["entropy"]) < 1e-9

    def test_huffman_tree_is_dict(self, model):
        result = model.compute({"message": "abcde"})
        assert isinstance(result["huffman_tree"], dict)
        assert len(result["huffman_tree"]) == 5

    def test_qalam_score_range(self, model):
        result = model.compute({"message": "quran and science"})
        assert 0.0 <= result["qalam_score"] <= 1.0

    def test_entropy_positive_for_varied_message(self, model):
        result = model.compute({"message": "abcde"})
        assert result["entropy"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-446"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
