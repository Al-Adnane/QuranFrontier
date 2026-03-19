#!/usr/bin/env python3
"""Tests for QiraatGenderAgreementVariation (QSM-712)."""
import pytest
from science.qiraat_gender_agreement_variation.qiraat_gender_agreement_variation import (
    QiraatGenderAgreementVariation,
)


class TestQiraatGenderAgreementVariation:

    @pytest.fixture
    def model(self):
        return QiraatGenderAgreementVariation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-712"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "النشر" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("FEM" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"noun_gender": "masculine", "verb_gender": "masculine", "agreement_type": "full"})
        for key in ("grammatical_status", "semantic_effect", "agreement_score", "marked_reading"):
            assert key in result

    def test_full_agreement_score(self, model):
        result = model.compute({"noun_gender": "feminine", "verb_gender": "feminine", "agreement_type": "full"})
        assert result["agreement_score"] == 1.0

    def test_full_agreement_not_marked(self, model):
        result = model.compute({"noun_gender": "masculine", "verb_gender": "masculine", "agreement_type": "full"})
        assert result["marked_reading"] is False

    def test_mismatch_score(self, model):
        result = model.compute({"noun_gender": "feminine", "verb_gender": "masculine", "agreement_type": "mismatch"})
        assert result["agreement_score"] == 0.5

    def test_mismatch_marked(self, model):
        result = model.compute({"noun_gender": "feminine", "verb_gender": "masculine", "agreement_type": "mismatch"})
        assert result["marked_reading"] is True

    def test_partial_agreement_score(self, model):
        result = model.compute({"noun_gender": "masculine", "verb_gender": "feminine", "agreement_type": "partial"})
        assert result["agreement_score"] == 0.5

    def test_partial_agreement_marked(self, model):
        result = model.compute({"noun_gender": "masculine", "verb_gender": "feminine", "agreement_type": "partial"})
        assert result["marked_reading"] is True

    def test_semantic_effect_string(self, model):
        result = model.compute({"noun_gender": "feminine", "verb_gender": "masculine", "agreement_type": "mismatch"})
        assert isinstance(result["semantic_effect"], str)
        assert len(result["semantic_effect"]) > 0

    def test_grammatical_status_string(self, model):
        result = model.compute({"noun_gender": "masculine", "verb_gender": "masculine", "agreement_type": "full"})
        assert isinstance(result["grammatical_status"], str)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
