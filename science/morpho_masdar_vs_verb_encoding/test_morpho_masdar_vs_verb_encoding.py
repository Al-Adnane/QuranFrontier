#!/usr/bin/env python3
"""Tests for MorphoMasdarVsVerbEncoding (QSM-770)."""
import pytest
from science.morpho_masdar_vs_verb_encoding.morpho_masdar_vs_verb_encoding import (
    MorphoMasdarVsVerbEncoding,
)


class TestMorphoMasdarVsVerbEncoding:

    @pytest.fixture
    def model(self):
        return MorphoMasdarVsVerbEncoding()

    def test_initialization(self, model):
        assert model.model_id == "QSM-770"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"form": "verb", "root": "k-t-b", "argument_structure": []})
        for key in ("ontological_type", "time_reference", "aspect", "nominalizes"):
            assert key in result

    def test_verb_event_type(self, model):
        result = model.compute({"form": "verb", "root": "k-t-b", "argument_structure": []})
        assert result["ontological_type"] == "Event"
        assert result["time_reference"] is True

    def test_masdar_process_type(self, model):
        result = model.compute({"form": "masdar", "root": "k-t-b", "argument_structure": []})
        assert result["ontological_type"] == "Process"
        assert result["nominalizes"] is True
        assert result["time_reference"] is False

    def test_ism_entity_type(self, model):
        result = model.compute({"form": "ism", "root": "k-t-b", "argument_structure": []})
        assert result["ontological_type"] == "Entity"

    def test_verb_does_not_nominalize(self, model):
        result = model.compute({"form": "verb", "root": "k-t-b", "argument_structure": []})
        assert result["nominalizes"] is False

    def test_invalid_form_defaults_to_verb(self, model):
        result = model.compute({"form": "invalid", "root": "k-t-b", "argument_structure": []})
        assert result["ontological_type"] == "Event"

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0
