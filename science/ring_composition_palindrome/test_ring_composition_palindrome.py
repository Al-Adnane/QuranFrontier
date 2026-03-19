#!/usr/bin/env python3
"""Tests for RingCompositionPalindrome (QSM-227)."""
import pytest
from science.ring_composition_palindrome.ring_composition_palindrome import RingCompositionPalindrome


class TestRingCompositionPalindrome:

    @pytest.fixture
    def model(self):
        return RingCompositionPalindrome()

    def test_initialization(self, model):
        assert model.model_id == "QSM-227"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        src = model.islamic_source.lower()
        assert "ring" in src or "chiast" in src

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("palindrome" in s.lower() or "symmetry" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"thematic_sequence": ["A", "B", "A"]})
        for key in ("is_palindrome", "symmetry_score", "center_element",
                    "ring_depth", "chiastic_score"):
            assert key in result

    def test_perfect_palindrome(self, model):
        result = model.compute({"thematic_sequence": ["A", "B", "C", "B", "A"]})
        assert result["is_palindrome"] is True
        assert result["symmetry_score"] == 1.0

    def test_non_palindrome(self, model):
        result = model.compute({"thematic_sequence": ["A", "B", "C", "D", "E"]})
        assert result["is_palindrome"] is False

    def test_center_element_odd(self, model):
        result = model.compute({"thematic_sequence": ["X", "Y", "Z", "Y", "X"]})
        assert result["center_element"] == "Z"

    def test_center_element_even(self, model):
        result = model.compute({"thematic_sequence": ["A", "B", "B", "A"]})
        assert result["center_element"] is None

    def test_ring_depth(self, model):
        result = model.compute({"thematic_sequence": ["A", "B", "C", "B", "A"]})
        assert result["ring_depth"] == 2

    def test_symmetry_score_range(self, model):
        result = model.compute({"thematic_sequence": ["A", "B", "C", "D", "A"]})
        assert 0.0 <= result["symmetry_score"] <= 1.0

    def test_chiastic_score_equals_symmetry(self, model):
        result = model.compute({"thematic_sequence": ["A", "B", "C", "B", "A"]})
        assert result["chiastic_score"] == result["symmetry_score"]

    def test_single_element(self, model):
        result = model.compute({"thematic_sequence": ["A"]})
        assert result["is_palindrome"] is True
        assert result["center_element"] == "A"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
