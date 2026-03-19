#!/usr/bin/env python3
"""Tests for MorphoFormVIIPassiveSpontaneous (QSM-766)."""
import pytest
from science.morpho_form_vii_passive_spontaneous.morpho_form_vii_passive_spontaneous import (
    MorphoFormVIIPassiveSpontaneous,
)


class TestMorphoFormVIIPassiveSpontaneous:

    @pytest.fixture
    def model(self):
        return MorphoFormVIIPassiveSpontaneous()

    def test_initialization(self, model):
        assert model.model_id == "QSM-766"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"form_i_transitive": "break", "trigger": "x", "spontaneous": True})
        for key in ("form_vii_meaning", "agent_suppressed", "event_type", "causation_source"):
            assert key in result

    def test_agent_always_suppressed(self, model):
        for spontaneous in (True, False):
            result = model.compute({"form_i_transitive": "break", "trigger": "x", "spontaneous": spontaneous})
            assert result["agent_suppressed"] is True

    def test_spontaneous_internal(self, model):
        result = model.compute({"form_i_transitive": "break", "trigger": "heat", "spontaneous": True})
        assert result["causation_source"] == "internal"
        assert result["event_type"] == "spontaneous"

    def test_passive_suppressed_external(self, model):
        result = model.compute({"form_i_transitive": "open", "trigger": "s", "spontaneous": False})
        assert result["causation_source"] == "suppressed_external"
        assert result["event_type"] == "anti-causative"

    def test_meaning_not_empty(self, model):
        result = model.compute({})
        assert len(result["form_vii_meaning"]) > 0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0
