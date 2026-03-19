#!/usr/bin/env python3
"""Tests for BalaghaMajazMursalMetonymy (QSM-782)."""
import pytest
from science.balagha_majaz_mursal_metonymy.balagha_majaz_mursal_metonymy import (
    BalaghaMajazMursalMetonymy,
)


class TestBalaghaMajazMursalMetonymy:

    @pytest.fixture
    def model(self):
        return BalaghaMajazMursalMetonymy()

    def test_initialization(self, model):
        assert model.model_id == "QSM-782"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الإيضاح" in model.islamic_source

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
        result = model.compute({
            "expressed_term": "rain",
            "intended_term": "blessing",
            "relation_type": "cause",
        })
        for key in ("metonymy_type", "inferential_steps", "relation_strength", "pragmatic_enrichment"):
            assert key in result

    def test_all_six_relation_types(self, model):
        for rel in ("cause", "effect", "whole", "part", "container", "contained"):
            result = model.compute({"relation_type": rel})
            assert result["inferential_steps"] >= 1
            assert 0 < result["relation_strength"] <= 1.0

    def test_whole_part_strength_high(self, model):
        result = model.compute({"relation_type": "whole"})
        assert result["relation_strength"] >= 0.8

    def test_cause_effect_strength_lower(self, model):
        r_cause = model.compute({"relation_type": "cause"})
        r_whole = model.compute({"relation_type": "whole"})
        assert r_whole["relation_strength"] > r_cause["relation_strength"]

    def test_pragmatic_enrichment_contains_terms(self, model):
        result = model.compute({
            "expressed_term": "sky",
            "intended_term": "rain",
            "relation_type": "cause",
        })
        assert "sky" in result["pragmatic_enrichment"] or "rain" in result["pragmatic_enrichment"]

    def test_metonymy_type_contains_arabic(self, model):
        result = model.compute({"relation_type": "cause"})
        assert "السببية" in result["metonymy_type"]

    def test_invalid_relation_defaults_to_cause(self, model):
        result = model.compute({"relation_type": "unknown"})
        assert "cause" in result["metonymy_type"].lower() or "السببية" in result["metonymy_type"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
