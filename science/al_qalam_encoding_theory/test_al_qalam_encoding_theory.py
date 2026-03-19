#!/usr/bin/env python3
"""Tests for AlQalamEncodingTheory (QSM-368)."""
import math
import pytest
from science.al_qalam_encoding_theory.al_qalam_encoding_theory import AlQalamEncodingTheory


class TestAlQalamEncodingTheory:

    @pytest.fixture
    def model(self):
        return AlQalamEncodingTheory()

    def test_initialization(self, model):
        assert model.model_id == "QSM-368"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert any("Huffman" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("entropy" in e.lower() for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("codewords", "average_code_length", "entropy", "compression_ratio", "qalam_score"):
            assert key in result

    def test_all_symbols_encoded(self, model):
        symbols = ["a", "b", "c", "d"]
        result = model.compute({"symbols": symbols, "frequencies": [4.0, 3.0, 2.0, 1.0]})
        for s in symbols:
            assert s in result["codewords"]

    def test_huffman_optimality_bound(self, model):
        result = model.compute({"symbols": ["a", "b", "c", "d"], "frequencies": [4.0, 3.0, 2.0, 1.0]})
        assert result["entropy"] <= result["average_code_length"] + 0.01

    def test_uniform_distribution_entropy(self, model):
        result = model.compute({"symbols": ["a", "b", "c", "d"], "frequencies": [1.0, 1.0, 1.0, 1.0]})
        assert abs(result["entropy"] - 2.0) < 0.01  # 2 bits for 4 symbols

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-368"
