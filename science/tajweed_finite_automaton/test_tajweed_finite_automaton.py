#!/usr/bin/env python3
"""Tests for TajweedFiniteAutomaton (QSM-222)."""
import pytest
from science.tajweed_finite_automaton.tajweed_finite_automaton import TajweedFiniteAutomaton


class TestTajweedFiniteAutomaton:

    @pytest.fixture
    def model(self):
        return TajweedFiniteAutomaton()

    def test_initialization(self, model):
        assert model.model_id == "QSM-222"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        src = model.islamic_source.lower()
        assert "tajweed" in src or "izhar" in src

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("DFA" in s or "state" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"input_sequence": ["n", "b"]})
        for key in ("accepted", "states_visited", "rule_applications", "n_transitions", "tajweed_score"):
            assert key in result

    def test_iqlab_rule(self, model):
        result = model.compute({"input_sequence": ["n", "b"]})
        assert result["rule_applications"]["iqlab"] >= 1

    def test_izhar_rule(self, model):
        result = model.compute({"input_sequence": ["n", "a"]})
        assert result["rule_applications"]["izhar"] >= 1

    def test_idgham_rule(self, model):
        result = model.compute({"input_sequence": ["n", "m"]})
        assert result["rule_applications"]["idgham"] >= 1

    def test_ikhfa_rule(self, model):
        result = model.compute({"input_sequence": ["n", "t"]})
        assert result["rule_applications"]["ikhfa"] >= 1

    def test_tajweed_score_range(self, model):
        result = model.compute({"input_sequence": ["n", "b", "a"]})
        assert 0.0 <= result["tajweed_score"] <= 1.0

    def test_states_visited_length(self, model):
        seq = ["n", "b"]
        result = model.compute({"input_sequence": seq})
        assert len(result["states_visited"]) == len(seq) + 1  # +1 for initial state

    def test_n_transitions(self, model):
        seq = ["n", "b", "a"]
        result = model.compute({"input_sequence": seq})
        assert result["n_transitions"] == len(seq)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
