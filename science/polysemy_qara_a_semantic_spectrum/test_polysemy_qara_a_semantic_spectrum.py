#!/usr/bin/env python3
"""Tests for PolysemyQaraASemanticSpectrum (QSM-720)."""
import math
import pytest
from science.polysemy_qara_a_semantic_spectrum.polysemy_qara_a_semantic_spectrum import (
    PolysemyQaraASemanticSpectrum,
)


class TestPolysemyQaraASemanticSpectrum:

    @pytest.fixture
    def model(self):
        return PolysemyQaraASemanticSpectrum()

    def test_initialization(self, model):
        assert model.model_id == "QSM-720"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "العلق" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("simplex" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"context_words": ["book"], "grammatical_form": "imperative"})
        for key in ("dominant_meaning", "meaning_scores", "entropy", "disambiguation_confidence"):
            assert key in result

    def test_meaning_scores_sum_to_one(self, model):
        result = model.compute({"context_words": ["aloud", "prayer"], "grammatical_form": "imperative"})
        total = sum(result["meaning_scores"].values())
        assert abs(total - 1.0) < 1e-9

    def test_dominant_meaning_is_in_meanings(self, model):
        result = model.compute({"context_words": [], "grammatical_form": "default"})
        assert result["dominant_meaning"] in PolysemyQaraASemanticSpectrum.MEANINGS

    def test_entropy_non_negative(self, model):
        result = model.compute({"context_words": [], "grammatical_form": "default"})
        assert result["entropy"] >= 0.0

    def test_confidence_range(self, model):
        result = model.compute({"context_words": ["book"], "grammatical_form": "past"})
        assert 0.0 <= result["disambiguation_confidence"] <= 1.0

    def test_book_context_selects_read(self, model):
        result = model.compute({"context_words": ["book", "text", "kitab"], "grammatical_form": "default"})
        assert result["dominant_meaning"] == "read"

    def test_aloud_context_selects_recite(self, model):
        result = model.compute({"context_words": ["aloud", "voice", "quran"], "grammatical_form": "present"})
        assert result["dominant_meaning"] == "recite"

    def test_clues_reduce_entropy(self, model):
        r_no_ctx = model.compute({"context_words": [], "grammatical_form": "default"})
        r_with_ctx = model.compute({"context_words": ["book", "text", "kitab"], "grammatical_form": "default"})
        assert r_with_ctx["entropy"] <= r_no_ctx["entropy"]

    def test_all_six_meanings_present(self, model):
        result = model.compute({})
        scores = result["meaning_scores"]
        for meaning in PolysemyQaraASemanticSpectrum.MEANINGS:
            assert meaning in scores

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
