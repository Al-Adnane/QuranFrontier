#!/usr/bin/env python3
"""Tests for PolysemyKalimaSpeechActTypes (QSM-725)."""
import pytest
from science.polysemy_kalima_speech_act_types.polysemy_kalima_speech_act_types import (
    PolysemyKalimaSpeechActTypes,
)


class TestPolysemyKalimaSpeechActTypes:

    @pytest.fixture
    def model(self):
        return PolysemyKalimaSpeechActTypes()

    def test_initialization(self, model):
        assert model.model_id == "QSM-725"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "التوبة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("speech" in s.lower() or "illocutionary" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"referent_clues": ["Isa"]})
        for key in ("kalima_type", "illocutionary_force", "propositional_content", "type_signature"):
            assert key in result

    def test_isa_yields_entity(self, model):
        result = model.compute({"referent_clues": ["Isa"]})
        assert result["kalima_type"] == "entity"

    def test_jesus_yields_entity(self, model):
        result = model.compute({"referent_clues": ["Jesus"]})
        assert result["kalima_type"] == "entity"

    def test_kun_yields_decree(self, model):
        result = model.compute({"referent_clues": ["kun"]})
        assert result["kalima_type"] == "decree"

    def test_command_yields_decree(self, model):
        result = model.compute({"referent_clues": ["command"]})
        assert result["kalima_type"] == "decree"

    def test_type_signature_union(self, model):
        result = model.compute({})
        assert "UTTERANCE" in result["type_signature"]
        assert "DECREE" in result["type_signature"]
        assert "ENTITY" in result["type_signature"]

    def test_type_signature_constant(self, model):
        r1 = model.compute({"referent_clues": ["Isa"]})
        r2 = model.compute({"referent_clues": ["kun"]})
        assert r1["type_signature"] == r2["type_signature"]

    def test_illocutionary_force_non_empty(self, model):
        result = model.compute({"referent_clues": ["Isa"]})
        assert isinstance(result["illocutionary_force"], str)
        assert len(result["illocutionary_force"]) > 0

    def test_context_word_detection(self, model):
        result = model.compute({"context": "Isa was created", "referent_clues": []})
        assert result["kalima_type"] == "entity"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
