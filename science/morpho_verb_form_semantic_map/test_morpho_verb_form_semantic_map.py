#!/usr/bin/env python3
"""Tests for MorphoVerbFormSemanticMap (QSM-779)."""
import pytest
from science.morpho_verb_form_semantic_map.morpho_verb_form_semantic_map import (
    MorphoVerbFormSemanticMap,
)


class TestMorphoVerbFormSemanticMap:

    @pytest.fixture
    def model(self):
        return MorphoVerbFormSemanticMap()

    def test_initialization(self, model):
        assert model.model_id == "QSM-779"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"form_number": 1, "root_meaning": "write"})
        for key in ("derived_meaning", "functor_applied", "semantic_distance_from_base", "arity_change"):
            assert key in result

    def test_form_1_zero_distance(self, model):
        result = model.compute({"form_number": 1, "root_meaning": "write"})
        assert result["semantic_distance_from_base"] == 0.0

    def test_form_2_distance_and_arity(self, model):
        result = model.compute({"form_number": 2, "root_meaning": "write"})
        assert result["semantic_distance_from_base"] == 1.0
        assert result["arity_change"] == 1

    def test_form_4_distance(self, model):
        result = model.compute({"form_number": 4, "root_meaning": "enter"})
        assert result["semantic_distance_from_base"] == 1.2

    def test_form_5_distance(self, model):
        result = model.compute({"form_number": 5, "root_meaning": "learn"})
        assert result["semantic_distance_from_base"] == 1.5

    def test_form_7_negative_arity(self, model):
        result = model.compute({"form_number": 7, "root_meaning": "break"})
        assert result["arity_change"] == -1

    def test_form_10_max_distance(self, model):
        result = model.compute({"form_number": 10, "root_meaning": "forgive"})
        assert result["semantic_distance_from_base"] == 2.0

    def test_all_forms_have_valid_output(self, model):
        for f in range(1, 11):
            result = model.compute({"form_number": f, "root_meaning": "write"})
            assert isinstance(result["semantic_distance_from_base"], float)
            assert isinstance(result["arity_change"], int)

    def test_invalid_form_defaults_to_1(self, model):
        result = model.compute({"form_number": 99, "root_meaning": "write"})
        assert result["semantic_distance_from_base"] == 0.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0
