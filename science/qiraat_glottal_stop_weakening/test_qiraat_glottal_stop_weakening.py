#!/usr/bin/env python3
"""Tests for QiraatGlottalStopWeakening (QSM-715)."""
import pytest
from science.qiraat_glottal_stop_weakening.qiraat_glottal_stop_weakening import (
    QiraatGlottalStopWeakening,
)


class TestQiraatGlottalStopWeakening:

    @pytest.fixture
    def model(self):
        return QiraatGlottalStopWeakening()

    def test_initialization(self, model):
        assert model.model_id == "QSM-715"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "تخفيف" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("hamza" in s.lower() or "ʔ" in s or "deletion" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"environment": "intervocalic", "preceding_vowel": "a", "qiraa": "warsh"})
        for key in ("output_segment", "deletion_probability", "glide_quality", "opacity"):
            assert key in result

    def test_deletion_probability_range(self, model):
        for env in ("prevocalic", "intervocalic", "word_final"):
            result = model.compute({"environment": env, "preceding_vowel": "a", "qiraa": "hafs"})
            assert 0.0 <= result["deletion_probability"] <= 1.0

    def test_intervocalic_higher_than_word_final(self, model):
        r_iv = model.compute({"environment": "intervocalic", "preceding_vowel": "a", "qiraa": "warsh"})
        r_wf = model.compute({"environment": "word_final", "preceding_vowel": "a", "qiraa": "warsh"})
        assert r_iv["deletion_probability"] > r_wf["deletion_probability"]

    def test_u_vowel_produces_w_glide(self, model):
        result = model.compute({"environment": "prevocalic", "preceding_vowel": "u", "qiraa": "hafs"})
        assert result["glide_quality"] == "w"

    def test_a_vowel_produces_j_glide(self, model):
        result = model.compute({"environment": "prevocalic", "preceding_vowel": "a", "qiraa": "hafs"})
        assert result["glide_quality"] == "j"

    def test_i_vowel_produces_j_glide(self, model):
        result = model.compute({"environment": "intervocalic", "preceding_vowel": "i", "qiraa": "hafs"})
        assert result["glide_quality"] == "j"

    def test_output_segment_string(self, model):
        result = model.compute({"environment": "intervocalic", "preceding_vowel": "a", "qiraa": "warsh"})
        assert isinstance(result["output_segment"], str)
        assert len(result["output_segment"]) > 0

    def test_opacity_bool(self, model):
        result = model.compute({"environment": "intervocalic", "preceding_vowel": "u", "qiraa": "warsh"})
        assert isinstance(result["opacity"], bool)

    def test_opacity_false_non_intervocalic(self, model):
        result = model.compute({"environment": "word_final", "preceding_vowel": "u", "qiraa": "hafs"})
        assert result["opacity"] is False

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
