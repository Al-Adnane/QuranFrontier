#!/usr/bin/env python3
"""Tests for MorphoFormIBaseIntransitive (QSM-760)."""
import pytest
from science.morpho_form_i_base_intransitive.morpho_form_i_base_intransitive import (
    MorphoFormIBaseIntransitive,
)


class TestMorphoFormIBaseIntransitive:

    @pytest.fixture
    def model(self):
        return MorphoFormIBaseIntransitive()

    def test_initialization(self, model):
        assert model.model_id == "QSM-760"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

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
        result = model.compute({"root": "k-t-b", "vowel_pattern": "a-a", "subject": "zayd"})
        for key in ("predicate_type", "arity", "action_type", "aspect_class"):
            assert key in result

    def test_arity_always_one(self, model):
        for pattern in ("a-a", "a-i", "a-u"):
            result = model.compute({"root": "x-x-x", "vowel_pattern": pattern, "subject": "s"})
            assert result["arity"] == 1

    def test_aa_pattern_activity(self, model):
        result = model.compute({"root": "k-t-b", "vowel_pattern": "a-a", "subject": "zayd"})
        assert result["predicate_type"] == "activity"
        assert result["aspect_class"] == "dynamic"

    def test_ai_pattern_state(self, model):
        result = model.compute({"root": "f-h-m", "vowel_pattern": "a-i", "subject": "zayd"})
        assert result["predicate_type"] == "state"
        assert result["aspect_class"] == "stative"

    def test_au_pattern_quality(self, model):
        result = model.compute({"root": "h-s-n", "vowel_pattern": "a-u", "subject": "zayd"})
        assert result["predicate_type"] == "quality"
        assert result["aspect_class"] == "dispositional"

    def test_invalid_pattern_defaults(self, model):
        result = model.compute({"root": "k-t-b", "vowel_pattern": "invalid", "subject": "s"})
        assert result["predicate_type"] == "activity"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
