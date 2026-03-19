#!/usr/bin/env python3
"""Tests for PolysemyDinMultilayer (QSM-738)."""
import pytest
from science.polysemy_din_multilayer.polysemy_din_multilayer import PolysemyDinMultilayer


class TestPolysemyDinMultilayer:

    @pytest.fixture
    def model(self):
        return PolysemyDinMultilayer()

    def test_initialization(self, model):
        assert model.model_id == "QSM-738"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "الفاتحة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("decision" in s.lower() or "tree" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"temporal_marker": "yawm"})
        for key in ("din_sense", "classification_confidence", "legal_reading", "eschatological"):
            assert key in result

    def test_yawm_yields_recompense(self, model):
        result = model.compute({"temporal_marker": "yawm"})
        assert result["din_sense"] == "recompense_judgment"

    def test_yawm_eschatological(self, model):
        result = model.compute({"temporal_marker": "yawm"})
        assert result["eschatological"] is True

    def test_milla_yields_religion(self, model):
        result = model.compute({"syntactic_context": "milla"})
        assert result["din_sense"] == "religion_creed"

    def test_religion_legal_reading(self, model):
        result = model.compute({"syntactic_context": "milla"})
        assert result["legal_reading"] is True

    def test_confidence_range(self, model):
        result = model.compute({"temporal_marker": "yawm"})
        assert 0.0 <= result["classification_confidence"] <= 1.0

    def test_eschatological_bool(self, model):
        result = model.compute({"temporal_marker": "yawm"})
        assert isinstance(result["eschatological"], bool)

    def test_legal_reading_bool(self, model):
        result = model.compute({})
        assert isinstance(result["legal_reading"], bool)

    def test_obedience_domain(self, model):
        result = model.compute({"semantic_domain": "obedience"})
        assert result["din_sense"] == "obedience_taah"

    def test_default_when_no_match(self, model):
        result = model.compute({"temporal_marker": "unknown", "syntactic_context": "unknown", "semantic_domain": "unknown"})
        assert result["din_sense"] is not None

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
