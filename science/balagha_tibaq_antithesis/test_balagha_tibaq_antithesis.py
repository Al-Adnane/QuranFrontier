#!/usr/bin/env python3
"""Tests for BalaghaTibaqAntithesis (QSM-784)."""
import pytest
from science.balagha_tibaq_antithesis.balagha_tibaq_antithesis import BalaghaTibaqAntithesis


class TestBalaghaTibaqAntithesis:

    @pytest.fixture
    def model(self):
        return BalaghaTibaqAntithesis()

    def test_initialization(self, model):
        assert model.model_id == "QSM-784"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "الطباق" in model.islamic_source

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
        result = model.compute({"word_a": "light", "word_b": "dark", "tibaq_type": "ijab"})
        for key in ("opposition_type", "semantic_distance", "balance_score", "negation_involved"):
            assert key in result

    def test_salb_negation_involved(self, model):
        result = model.compute({"word_a": "see", "word_b": "not-see", "tibaq_type": "salb"})
        assert result["negation_involved"] is True

    def test_ijab_no_negation(self, model):
        result = model.compute({"word_a": "light", "word_b": "dark", "tibaq_type": "ijab"})
        assert result["negation_involved"] is False

    def test_semantic_distance_range(self, model):
        result = model.compute({"word_a": "light", "word_b": "dark", "tibaq_type": "ijab"})
        assert 0.0 <= result["semantic_distance"] <= 1.0

    def test_salb_semantic_distance_max(self, model):
        result = model.compute({"word_a": "see", "word_b": "not-see", "tibaq_type": "salb"})
        assert result["semantic_distance"] == 1.0

    def test_balance_score_range(self, model):
        result = model.compute({"word_a": "light", "word_b": "dark", "tibaq_type": "ijab"})
        assert 0.0 <= result["balance_score"] <= 1.0

    def test_opposition_type_ijab(self, model):
        result = model.compute({"tibaq_type": "ijab"})
        assert result["opposition_type"] == "contrary"

    def test_opposition_type_salb(self, model):
        result = model.compute({"tibaq_type": "salb"})
        assert result["opposition_type"] == "contradictory"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
