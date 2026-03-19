#!/usr/bin/env python3
"""Tests for AlMaidahContractAutomaton (QSM-305)."""
import pytest
from science.al_maidah_contract_automaton.al_maidah_contract_automaton import AlMaidahContractAutomaton


class TestAlMaidahContractAutomaton:

    @pytest.fixture
    def model(self):
        return AlMaidahContractAutomaton()

    def test_initialization(self, model):
        assert model.model_id == "QSM-305"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("FSA" in s or "automaton" in s.lower() or "state" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"obligations": ["A", "B"], "fulfilled": [True, True]})
        for key in ("state", "fulfilled_count", "completion_ratio", "is_complete", "contract_score"):
            assert key in result

    def test_all_fulfilled_complete(self, model):
        result = model.compute({"obligations": ["A", "B", "C"], "fulfilled": [True, True, True]})
        assert result["is_complete"] is True
        assert result["state"] == "COMPLETE"
        assert result["contract_score"] == 1.0

    def test_none_fulfilled_pending(self, model):
        result = model.compute({"obligations": ["A", "B", "C"], "fulfilled": [False, False, False]})
        assert result["is_complete"] is False
        assert result["state"] == "PENDING"

    def test_completion_ratio(self, model):
        result = model.compute({"obligations": ["A", "B", "C", "D"], "fulfilled": [True, True, False, False]})
        assert abs(result["completion_ratio"] - 0.5) < 1e-9

    def test_fulfilled_count(self, model):
        result = model.compute({"obligations": ["A", "B", "C"], "fulfilled": [True, False, True]})
        assert result["fulfilled_count"] == 2

    def test_contract_score_range(self, model):
        result = model.compute({"obligations": ["A", "B"], "fulfilled": [True, False]})
        assert 0.0 <= result["contract_score"] <= 1.0

    def test_empty_obligations(self, model):
        result = model.compute({"obligations": [], "fulfilled": []})
        assert result["is_complete"] is True

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-305"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_partial_state(self, model):
        result = model.compute({"obligations": ["A", "B", "C"], "fulfilled": [True, False, False]})
        assert result["state"] in ("PARTIAL", "PENDING", "VIOLATED")
