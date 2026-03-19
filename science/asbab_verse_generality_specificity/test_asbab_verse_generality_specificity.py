#!/usr/bin/env python3
"""Tests for AsbabVerseGeneralitySpecificity (QSM-759)."""
import pytest
from science.asbab_verse_generality_specificity.asbab_verse_generality_specificity import (
    AsbabVerseGeneralitySpecificity,
)


class TestAsbabVerseGeneralitySpecificity:

    @pytest.fixture
    def model(self):
        return AsbabVerseGeneralitySpecificity()

    def test_initialization(self, model):
        assert model.model_id == "QSM-759"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "أصول الفقه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"general_wording": True, "scope_words": ["من"]})
        for key in ("legal_scope", "generalizability", "quantifier_type", "applicability_index"):
            assert key in result

    def test_general_wording_universal_quantifier(self, model):
        result = model.compute({"general_wording": True, "scope_words": []})
        assert result["quantifier_type"] == "universal"

    def test_specific_wording_particular_quantifier(self, model):
        result = model.compute({"general_wording": False, "scope_words": []})
        assert result["quantifier_type"] == "particular"

    def test_general_wording_all_people_scope(self, model):
        result = model.compute({"general_wording": True})
        assert result["legal_scope"] == "all_people"

    def test_specific_wording_specific_scope(self, model):
        result = model.compute({"general_wording": False})
        assert result["legal_scope"] == "specific_occasion"

    def test_universal_scope_words_high_generalizability(self, model):
        result = model.compute({"general_wording": True, "scope_words": ["من", "كل"]})
        assert result["generalizability"] >= 0.9

    def test_general_higher_applicability_than_specific(self, model):
        r_gen = model.compute({"general_wording": True})
        r_spe = model.compute({"general_wording": False})
        assert r_gen["applicability_index"] > r_spe["applicability_index"]

    def test_specific_applicability_index_low(self, model):
        result = model.compute({"general_wording": False})
        assert result["applicability_index"] == 0.3

    def test_applicability_index_range(self, model):
        result = model.compute({"general_wording": True, "scope_words": ["أي"]})
        assert 0.0 <= result["applicability_index"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True
