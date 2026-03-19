#!/usr/bin/env python3
"""Tests for MorphoBrokenPluralMorphophonology (QSM-775)."""
import pytest
from science.morpho_broken_plural_morphophonology.morpho_broken_plural_morphophonology import (
    MorphoBrokenPluralMorphophonology,
)


class TestMorphoBrokenPluralMorphophonology:

    @pytest.fixture
    def model(self):
        return MorphoBrokenPluralMorphophonology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-775"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"singular_wazn": "fiaaal", "plural_wazn": "fuuul", "semantic_class": "concrete"})
        for key in ("plural_type", "root_preserved", "pattern_change", "semantic_shift"):
            assert key in result

    def test_root_always_preserved(self, model):
        for plural in ("fuuul", "faaluun", "faalaat"):
            result = model.compute({"singular_wazn": "x", "plural_wazn": plural, "semantic_class": "x"})
            assert result["root_preserved"] is True

    def test_taksir_detected(self, model):
        result = model.compute({"singular_wazn": "fiaaal", "plural_wazn": "fuuul", "semantic_class": "concrete"})
        assert result["plural_type"] == "taksir"
        assert result["pattern_change"] == "vowel_rearrangement"

    def test_salim_m_detected(self, model):
        result = model.compute({"singular_wazn": "faail", "plural_wazn": "faaliluun", "semantic_class": "animate"})
        assert result["plural_type"] == "salim_m"

    def test_salim_f_detected(self, model):
        result = model.compute({"singular_wazn": "faaila", "plural_wazn": "faaiaaat", "semantic_class": "abstract"})
        assert result["plural_type"] == "salim_f"

    def test_semantic_shift_range(self, model):
        result = model.compute({"singular_wazn": "fiaaal", "plural_wazn": "fuuul", "semantic_class": "concrete"})
        assert 0.0 <= result["semantic_shift"] <= 1.0

    def test_taksir_higher_shift_than_salim(self, model):
        r_taksir = model.compute({"singular_wazn": "fiaaal", "plural_wazn": "fuuul", "semantic_class": "x"})
        r_salim = model.compute({"singular_wazn": "faail", "plural_wazn": "faaluun", "semantic_class": "x"})
        assert r_taksir["semantic_shift"] >= r_salim["semantic_shift"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0
