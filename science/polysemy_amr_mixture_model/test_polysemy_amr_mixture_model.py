#!/usr/bin/env python3
"""Tests for PolysemyAmrMixtureModel (QSM-724)."""
import math
import pytest
from science.polysemy_amr_mixture_model.polysemy_amr_mixture_model import PolysemyAmrMixtureModel


class TestPolysemyAmrMixtureModel:

    @pytest.fixture
    def model(self):
        return PolysemyAmrMixtureModel()

    def test_initialization(self, model):
        assert model.model_id == "QSM-724"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "الشورى" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("GMM" in s or "Mixture" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"syntactic_role": "verb_object"})
        for key in ("meaning", "mixture_weights", "dominant_cluster", "log_likelihood"):
            assert key in result

    def test_verb_object_yields_command(self, model):
        result = model.compute({"syntactic_role": "verb_object", "following_particle": "bi", "semantic_domain": "general"})
        assert result["meaning"] == "command"

    def test_divine_context_yields_decree(self, model):
        result = model.compute({"syntactic_role": "default", "following_particle": "none", "semantic_domain": "divine_context"})
        assert result["meaning"] == "decree"

    def test_mixture_weights_sum_to_one(self, model):
        result = model.compute({"syntactic_role": "noun_phrase_subject"})
        total = sum(result["mixture_weights"].values())
        assert abs(total - 1.0) < 1e-9

    def test_all_meanings_in_weights(self, model):
        result = model.compute({})
        for m in PolysemyAmrMixtureModel.MEANINGS:
            assert m in result["mixture_weights"]

    def test_dominant_cluster_equals_meaning(self, model):
        result = model.compute({"syntactic_role": "verb_object"})
        assert result["dominant_cluster"] == result["meaning"]

    def test_log_likelihood_negative(self, model):
        result = model.compute({"syntactic_role": "verb_object"})
        assert result["log_likelihood"] <= 0

    def test_mixture_weights_positive(self, model):
        result = model.compute({"syntactic_role": "genitive"})
        assert all(v >= 0 for v in result["mixture_weights"].values())

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
