#!/usr/bin/env python3
"""Tests for PolysemyIlmKnowledgeTypes (QSM-731)."""
import pytest
from science.polysemy_ilm_knowledge_types.polysemy_ilm_knowledge_types import (
    PolysemyIlmKnowledgeTypes,
)


class TestPolysemyIlmKnowledgeTypes:

    @pytest.fixture
    def model(self):
        return PolysemyIlmKnowledgeTypes()

    def test_initialization(self, model):
        assert model.model_id == "QSM-731"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "البقرة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("knowledge" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"knowledge_mode": "witnessing"})
        for key in ("ilm_type", "certainty_level", "source_type", "transmission_mode"):
            assert key in result

    def test_witnessing_max_certainty(self, model):
        result = model.compute({"knowledge_mode": "witnessing"})
        assert result["certainty_level"] == 1.0

    def test_witnessing_revealed(self, model):
        result = model.compute({"knowledge_mode": "witnessing"})
        assert result["transmission_mode"] == "revealed"

    def test_acquaintance_certainty(self, model):
        result = model.compute({"knowledge_mode": "acquaintance"})
        assert result["certainty_level"] == 0.9

    def test_propositional_certainty(self, model):
        result = model.compute({"knowledge_mode": "propositional"})
        assert result["certainty_level"] == 0.7

    def test_certainty_ordering(self, model):
        r_w = model.compute({"knowledge_mode": "witnessing"})
        r_a = model.compute({"knowledge_mode": "acquaintance"})
        r_p = model.compute({"knowledge_mode": "propositional"})
        assert r_w["certainty_level"] > r_a["certainty_level"] > r_p["certainty_level"]

    def test_certainty_range(self, model):
        for mode in ["acquaintance", "propositional", "procedural", "witnessing"]:
            result = model.compute({"knowledge_mode": mode})
            assert 0.0 <= result["certainty_level"] <= 1.0

    def test_ilm_type_is_string(self, model):
        result = model.compute({"knowledge_mode": "acquaintance"})
        assert isinstance(result["ilm_type"], str)

    def test_source_type_is_string(self, model):
        result = model.compute({"knowledge_mode": "propositional"})
        assert isinstance(result["source_type"], str)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
