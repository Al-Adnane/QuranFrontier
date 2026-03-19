#!/usr/bin/env python3
"""Tests for MorphoFormIVExternalCausative (QSM-763)."""
import pytest
from science.morpho_form_iv_external_causative.morpho_form_iv_external_causative import (
    MorphoFormIVExternalCausative,
)


class TestMorphoFormIVExternalCausative:

    @pytest.fixture
    def model(self):
        return MorphoFormIVExternalCausative()

    def test_initialization(self, model):
        assert model.model_id == "QSM-763"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"form_i_meaning": "learn", "causative_agent": "t", "theme": "s"})
        for key in ("form_iv_meaning", "cause_type", "transitivity_added", "agent_role"):
            assert key in result

    def test_transitivity_always_added(self, model):
        result = model.compute({"form_i_meaning": "sleep", "causative_agent": "x", "theme": "y"})
        assert result["transitivity_added"] is True

    def test_entry_into_type(self, model):
        result = model.compute({"form_i_meaning": "enter", "causative_agent": "g", "theme": "c"})
        assert result["cause_type"] == "entry_into"

    def test_attribution_type(self, model):
        result = model.compute({"form_i_meaning": "honor", "causative_agent": "k", "theme": "g"})
        assert result["cause_type"] == "attribution"

    def test_external_type_default(self, model):
        result = model.compute({"form_i_meaning": "run", "causative_agent": "a", "theme": "b"})
        assert result["cause_type"] == "external"

    def test_agent_role(self, model):
        result = model.compute({"form_i_meaning": "study", "causative_agent": "t", "theme": "s"})
        assert result["agent_role"] == "external_causer"

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0
