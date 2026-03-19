#!/usr/bin/env python3
"""Tests for BalaghaFasilaProsodyClosure (QSM-786)."""
import pytest
from science.balagha_fasila_prosody_closure.balagha_fasila_prosody_closure import (
    BalaghaFasilaProsodyClosure,
)


class TestBalaghaFasilaProsodyClosure:

    @pytest.fixture
    def model(self):
        return BalaghaFasilaProsodyClosure()

    def test_initialization(self, model):
        assert model.model_id == "QSM-786"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "الفاصلة" in model.islamic_source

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
        result = model.compute({"verse_endings": ["rahman", "rahim"]})
        for key in ("dominant_rhyme", "rhyme_consistency", "phoneme_frequency", "closure_score"):
            assert key in result

    def test_perfect_rhyme_consistency_one(self, model):
        # All end in 'm': rahim, karim, halim
        result = model.compute({"verse_endings": ["rahim", "karim", "halim"]})
        assert result["rhyme_consistency"] == 1.0

    def test_closure_score_range(self, model):
        result = model.compute({"verse_endings": ["abc", "def", "abc"]})
        assert -1.0 <= result["closure_score"] <= 1.0

    def test_phoneme_frequency_is_dict(self, model):
        result = model.compute({"verse_endings": ["ab", "ac"]})
        assert isinstance(result["phoneme_frequency"], dict)

    def test_phoneme_frequency_sums_to_verse_count(self, model):
        endings = ["rahman", "rahim", "karim"]
        result = model.compute({"verse_endings": endings})
        assert sum(result["phoneme_frequency"].values()) == len(endings)

    def test_mixed_rhyme_consistency_partial(self, model):
        result = model.compute({"verse_endings": ["abc", "abd", "abe", "abx"]})
        # No single rhyme dominates perfectly — last chars are c, d, e, x
        assert result["rhyme_consistency"] <= 0.5

    def test_dominant_rhyme_nonempty(self, model):
        result = model.compute({"verse_endings": ["la", "ma", "na"]})
        assert bool(result["dominant_rhyme"])

    def test_empty_endings_handled(self, model):
        result = model.compute({"verse_endings": []})
        assert isinstance(result, dict)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
