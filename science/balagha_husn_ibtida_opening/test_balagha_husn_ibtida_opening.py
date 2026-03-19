#!/usr/bin/env python3
"""Tests for BalaghaHusnIbtidaOpening (QSM-797)."""
import pytest
from science.balagha_husn_ibtida_opening.balagha_husn_ibtida_opening import (
    BalaghaHusnIbtidaOpening,
)


class TestBalaghaHusnIbtidaOpening:

    @pytest.fixture
    def model(self):
        return BalaghaHusnIbtidaOpening()

    def test_initialization(self, model):
        assert model.model_id == "QSM-797"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "الابتداء" in model.islamic_source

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
        result = model.compute({"divine_names": True, "topic_preview": True})
        for key in ("opening_quality", "attention_score", "divine_invocation", "thematic_coherence"):
            assert key in result

    def test_divine_names_max_attention(self, model):
        result = model.compute({"divine_names": True})
        assert result["attention_score"] == 1.0

    def test_no_divine_names_lower_attention(self, model):
        result = model.compute({"divine_names": False})
        assert result["attention_score"] < 1.0

    def test_topic_preview_high_coherence(self, model):
        result = model.compute({"topic_preview": True})
        assert result["thematic_coherence"] == 0.9

    def test_no_topic_preview_lower_coherence(self, model):
        result = model.compute({"topic_preview": False})
        assert result["thematic_coherence"] < 0.9

    def test_divine_invocation_matches_flag(self, model):
        r_true = model.compute({"divine_names": True})
        r_false = model.compute({"divine_names": False})
        assert r_true["divine_invocation"] is True
        assert r_false["divine_invocation"] is False

    def test_opening_quality_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["opening_quality"] <= 1.0

    def test_opening_quality_formula(self, model):
        result = model.compute({"divine_names": True, "topic_preview": True})
        expected = (result["attention_score"] + result["thematic_coherence"]) / 2
        assert abs(result["opening_quality"] - expected) < 1e-6

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
