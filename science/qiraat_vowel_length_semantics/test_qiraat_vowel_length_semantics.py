#!/usr/bin/env python3
"""Tests for QiraatVowelLengthSemantics (QSM-716)."""
import pytest
from science.qiraat_vowel_length_semantics.qiraat_vowel_length_semantics import (
    QiraatVowelLengthSemantics,
)


class TestQiraatVowelLengthSemantics:

    @pytest.fixture
    def model(self):
        return QiraatVowelLengthSemantics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-716"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "المد" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("mora" in s.lower() or "Mora" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "long"})
        for key in ("semantic_scope", "specificity", "aspectual_reading", "pragmatic_inference"):
            assert key in result

    def test_short_vowel_specificity(self, model):
        result = model.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "short"})
        assert result["specificity"] == 0.9

    def test_short_vowel_scope(self, model):
        result = model.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "short"})
        assert result["semantic_scope"] == "specific"

    def test_long_vowel_specificity(self, model):
        result = model.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "long"})
        assert result["specificity"] == 0.5

    def test_long_vowel_scope(self, model):
        result = model.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "long"})
        assert result["semantic_scope"] == "generic"

    def test_extra_long_scope(self, model):
        result = model.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "extra_long"})
        assert result["semantic_scope"] == "transcendent"

    def test_extra_long_specificity(self, model):
        result = model.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "extra_long"})
        assert result["specificity"] == 0.1

    def test_specificity_decreasing(self, model):
        r_s = model.compute({"vowel_length": "short"})
        r_l = model.compute({"vowel_length": "long"})
        r_xl = model.compute({"vowel_length": "extra_long"})
        assert r_s["specificity"] > r_l["specificity"] > r_xl["specificity"]

    def test_aspectual_reading_string(self, model):
        result = model.compute({"vowel_length": "long"})
        assert isinstance(result["aspectual_reading"], str)
        assert len(result["aspectual_reading"]) > 0

    def test_pragmatic_inference_string(self, model):
        result = model.compute({"vowel_length": "short"})
        assert isinstance(result["pragmatic_inference"], str)
        assert len(result["pragmatic_inference"]) > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
