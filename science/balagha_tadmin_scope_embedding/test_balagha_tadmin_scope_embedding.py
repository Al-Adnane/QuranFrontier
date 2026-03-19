#!/usr/bin/env python3
"""Tests for BalaghaTadminScopeEmbedding (QSM-780)."""
import pytest
from science.balagha_tadmin_scope_embedding.balagha_tadmin_scope_embedding import (
    BalaghaTadminScopeEmbedding,
)


class TestBalaghaTadminScopeEmbedding:

    @pytest.fixture
    def model(self):
        return BalaghaTadminScopeEmbedding()

    def test_initialization(self, model):
        assert model.model_id == "QSM-780"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الإعجاز" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("OUTER" in s or "valency" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({
            "outer_verb": "nasaha",
            "inner_meaning": "shafaqa",
            "preposition_triggered": "la",
        })
        for key in ("embedded_meaning", "scope", "valency_borrowed", "logical_form"):
            assert key in result

    def test_valency_borrowed_true_for_nonstd_prep(self, model):
        result = model.compute({
            "outer_verb": "nasaha",
            "inner_meaning": "shafaqa",
            "preposition_triggered": "la",
        })
        assert result["valency_borrowed"] is True

    def test_logical_form_contains_outer_inner(self, model):
        result = model.compute({
            "outer_verb": "nasaha",
            "inner_meaning": "shafaqa",
            "preposition_triggered": "la",
        })
        assert "OUTER" in result["logical_form"]
        assert "INNER" in result["logical_form"]

    def test_embedded_meaning_nonempty(self, model):
        result = model.compute({
            "outer_verb": "amara",
            "inner_meaning": "alzam",
            "preposition_triggered": "ala",
        })
        assert bool(result["embedded_meaning"])

    def test_scope_describes_preposition(self, model):
        result = model.compute({
            "outer_verb": "nasaha",
            "inner_meaning": "shafaqa",
            "preposition_triggered": "la",
        })
        assert "la" in result["scope"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert isinstance(result["valency_borrowed"], bool)
