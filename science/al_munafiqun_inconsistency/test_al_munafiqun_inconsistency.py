#!/usr/bin/env python3
"""Tests for AlMunafiqunInconsistency (QSM-363)."""
import pytest
from science.al_munafiqun_inconsistency.al_munafiqun_inconsistency import AlMunafiqunInconsistency


class TestAlMunafiqunInconsistency:

    @pytest.fixture
    def model(self):
        return AlMunafiqunInconsistency()

    def test_initialization(self, model):
        assert model.model_id == "QSM-363"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("inconsistency" in e for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({"beliefs": {"a": True}, "actions": {"a": False}})
        for key in ("inconsistencies", "consistency_score", "is_hypocritical", "munafiqun_score"):
            assert key in result

    def test_perfect_consistency(self, model):
        result = model.compute({
            "beliefs": {"prayer": True, "charity": False},
            "actions": {"prayer": True, "charity": False},
        })
        assert result["consistency_score"] == 1.0
        assert result["is_hypocritical"] is False

    def test_full_inconsistency(self, model):
        result = model.compute({
            "beliefs": {"a": True, "b": True},
            "actions": {"a": False, "b": False},
        })
        assert result["consistency_score"] == 0.0
        assert result["is_hypocritical"] is True

    def test_inconsistencies_list(self, model):
        result = model.compute({
            "beliefs": {"a": True, "b": False},
            "actions": {"a": False, "b": False},
        })
        assert len(result["inconsistencies"]) == 1
        assert result["inconsistencies"][0]["key"] == "a"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-363"
