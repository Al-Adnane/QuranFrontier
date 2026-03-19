#!/usr/bin/env python3
"""Tests for QafLetterComplexity (QSM-350)."""
import pytest
from science.qaf_letter_complexity.qaf_letter_complexity import QafLetterComplexity


class TestQafLetterComplexity:

    @pytest.fixture
    def model(self):
        return QafLetterComplexity()

    def test_initialization(self, model):
        assert model.model_id == "QSM-350"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"symbol": "Q", "context": ["a", "b", "c"]})
        for key in ("complexity_estimate", "compression_ratio", "mystery_score", "qaf_score"):
            assert key in result

    def test_complexity_positive(self, model):
        result = model.compute({"symbol": "Q", "context": ["x", "y"]})
        assert result["complexity_estimate"] > 0

    def test_mystery_score_range(self, model):
        result = model.compute({"symbol": "ق", "context": []})
        assert 0.0 <= result["mystery_score"] <= 1.0

    def test_qaf_score_range(self, model):
        result = model.compute({"symbol": "K", "context": ["a", "b", "c", "d"]})
        assert 0.0 <= result["qaf_score"] <= 1.0

    def test_compression_ratio_range(self, model):
        result = model.compute({"symbol": "Z", "context": ["z", "z", "z", "z"]})
        assert 0.0 <= result["compression_ratio"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-350"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_empty_context(self, model):
        result = model.compute({"symbol": "A", "context": []})
        assert isinstance(result, dict)

    def test_mystery_plus_compression_equals_one(self, model):
        result = model.compute({"symbol": "M", "context": ["n", "o", "p"]})
        assert abs(result["mystery_score"] + result["compression_ratio"] - 1.0) < 1e-9
