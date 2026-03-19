#!/usr/bin/env python3
"""Tests for BalaghaJinasParonomasia (QSM-785)."""
import pytest
from science.balagha_jinas_paronomasia.balagha_jinas_paronomasia import BalaghaJinasParonomasia


class TestBalaghaJinasParonomasia:

    @pytest.fixture
    def model(self):
        return BalaghaJinasParonomasia()

    def test_initialization(self, model):
        assert model.model_id == "QSM-785"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الجناس" in model.islamic_source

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
        result = model.compute({"word_a": "alam", "word_b": "ilm", "jinas_type": "naqis"})
        for key in ("phonetic_similarity", "semantic_similarity", "aesthetic_tension", "edit_distance"):
            assert key in result

    def test_tam_perfect_phonetic_similarity(self, model):
        result = model.compute({"word_a": "alam", "word_b": "alam", "jinas_type": "tam"})
        assert result["phonetic_similarity"] == 1.0

    def test_tam_low_semantic_similarity(self, model):
        result = model.compute({"word_a": "alam", "word_b": "alam", "jinas_type": "tam"})
        assert result["semantic_similarity"] < 0.2

    def test_aesthetic_tension_positive_for_tam(self, model):
        result = model.compute({"word_a": "alam", "word_b": "alam", "jinas_type": "tam"})
        assert result["aesthetic_tension"] > 0

    def test_phonetic_similarity_range(self, model):
        for jt in ("tam", "naqis", "muharraf", "mushakil"):
            r = model.compute({"word_a": "abc", "word_b": "abd", "jinas_type": jt})
            assert 0.0 <= r["phonetic_similarity"] <= 1.0

    def test_edit_distance_nonneg_int(self, model):
        result = model.compute({"word_a": "qalb", "word_b": "kalb", "jinas_type": "naqis"})
        assert isinstance(result["edit_distance"], int)
        assert result["edit_distance"] >= 0

    def test_identical_words_edit_zero_naqis(self, model):
        result = model.compute({"word_a": "abc", "word_b": "abc", "jinas_type": "naqis"})
        assert result["edit_distance"] == 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
