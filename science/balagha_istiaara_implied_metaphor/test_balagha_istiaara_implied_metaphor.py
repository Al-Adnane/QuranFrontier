#!/usr/bin/env python3
"""Tests for BalaghaIstiaaraImpliedMetaphor (QSM-788)."""
import pytest
from science.balagha_istiaara_implied_metaphor.balagha_istiaara_implied_metaphor import (
    BalaghaIstiaaraImpliedMetaphor,
)


class TestBalaghaIstiaaraImpliedMetaphor:

    @pytest.fixture
    def model(self):
        return BalaghaIstiaaraImpliedMetaphor()

    def test_initialization(self, model):
        assert model.model_id == "QSM-788"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الاستعارة" in model.islamic_source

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
        result = model.compute({"source_domain": "lion", "target_domain": "warrior"})
        for key in ("mapping", "entailments", "creativity_score", "conventionality"):
            assert key in result

    def test_creativity_plus_conventionality_equals_one(self, model):
        result = model.compute({"source_domain": "lion", "target_domain": "hero"})
        assert abs(result["creativity_score"] + result["conventionality"] - 1.0) < 1e-9

    def test_entailments_nonempty(self, model):
        result = model.compute({"source_domain": "fire"})
        assert len(result["entailments"]) > 0

    def test_mapping_is_dict(self, model):
        result = model.compute({"source_domain": "sea", "target_domain": "wisdom"})
        assert isinstance(result["mapping"], dict)

    def test_mapping_keys_match_entailments(self, model):
        result = model.compute({"source_domain": "lion", "target_domain": "warrior"})
        assert set(result["mapping"].keys()) == set(result["entailments"])

    def test_unknown_domain_produces_default_entailments(self, model):
        result = model.compute({"source_domain": "volcano", "target_domain": "anger"})
        assert len(result["entailments"]) > 0

    def test_conventional_domain_has_lower_creativity(self, model):
        r_conv = model.compute({"source_domain": "lion"})
        r_novel = model.compute({"source_domain": "volcano"})
        assert r_conv["creativity_score"] < r_novel["creativity_score"]

    def test_creativity_score_range(self, model):
        result = model.compute({"source_domain": "fire"})
        assert 0.0 <= result["creativity_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
