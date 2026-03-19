#!/usr/bin/env python3
"""Tests for MorphoConstructStateIdafa (QSM-778)."""
import pytest
from science.morpho_construct_state_idafa.morpho_construct_state_idafa import (
    MorphoConstructStateIdafa,
)


class TestMorphoConstructStateIdafa:

    @pytest.fixture
    def model(self):
        return MorphoConstructStateIdafa()

    def test_initialization(self, model):
        assert model.model_id == "QSM-778"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"head_noun": "bayt", "possessor": "Allah", "possessor_definite": True})
        for key in ("construction_definiteness", "semantic_relation", "sacredness_transfer", "genitive_role"):
            assert key in result

    def test_definite_possessor_max_definiteness(self, model):
        result = model.compute({"head_noun": "bayt", "possessor": "Allah", "possessor_definite": True})
        assert result["construction_definiteness"] == 1.0

    def test_indefinite_possessor_half(self, model):
        result = model.compute({"head_noun": "kitaab", "possessor": "tilmidh", "possessor_definite": False})
        assert result["construction_definiteness"] == 0.5

    def test_allah_sacredness_transfer(self, model):
        result = model.compute({"head_noun": "bayt", "possessor": "Allah", "possessor_definite": True})
        assert result["sacredness_transfer"] == 1.0

    def test_non_sacred_no_transfer(self, model):
        result = model.compute({"head_noun": "kitaab", "possessor": "zayd", "possessor_definite": True})
        assert result["sacredness_transfer"] == 0.0

    def test_genitive_role_not_empty(self, model):
        result = model.compute({"head_noun": "bayt", "possessor": "Allah", "possessor_definite": True})
        assert len(result["genitive_role"]) > 0

    def test_sacredness_range(self, model):
        result = model.compute({"head_noun": "bayt", "possessor": "zayd", "possessor_definite": True})
        assert 0.0 <= result["sacredness_transfer"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0
