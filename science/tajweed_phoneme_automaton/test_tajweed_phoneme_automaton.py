#!/usr/bin/env python3
"""Tests for TajweedPhonemeAutomaton (QSM-530)."""
import pytest
from science.tajweed_phoneme_automaton.tajweed_phoneme_automaton import TajweedPhonemeAutomaton


class TestTajweedPhonemeAutomaton:

    @pytest.fixture
    def model(self):
        return TajweedPhonemeAutomaton()

    @pytest.fixture
    def default_result(self, model):
        return model.compute({
            "sequence": ["n", "b", "m", "q", "n", "n", "l", "n", "r"],
            "apply_rules": True,
        })

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-530"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("FSA" in s or "Idgham" in s or "Ghunnah" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_ghunnah_duration_constant(self, model):
        assert model.GHUNNAH_DURATION == 2

    def test_f_ghunnah_hz(self, model):
        assert model.F_GHUNNAH_HZ == 250.0

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_result):
        for key in ("states", "rules_applied", "rule_counts",
                    "ghunnah_count", "ghunnah_duration", "transitions", "f_ghunnah_hz"):
            assert key in default_result

    def test_states_length(self, model, default_result):
        # states has len(sequence) + 1 entries
        assert len(default_result["states"]) == 10  # 9 phonemes + 1

    def test_rules_applied_length(self, model, default_result):
        assert len(default_result["rules_applied"]) == 9

    def test_transitions_length(self, model, default_result):
        assert len(default_result["transitions"]) == 9

    def test_iqlab_rule(self, model):
        result = model.compute({"sequence": ["n", "b"], "apply_rules": True})
        assert "iqlab" in result["rules_applied"]

    def test_idgham_rule(self, model):
        result = model.compute({"sequence": ["n", "l"], "apply_rules": True})
        assert "idgham" in result["rules_applied"]

    def test_ikhfaa_rule(self, model):
        result = model.compute({"sequence": ["n", "t"], "apply_rules": True})
        assert "ikhfaa" in result["rules_applied"]

    def test_qalqala_rule(self, model):
        # q in final position triggers qalqala
        result = model.compute({"sequence": ["q"], "apply_rules": True})
        assert "qalqala" in result["rules_applied"]

    def test_ghunnah_duration_calculation(self, model):
        result = model.compute({"sequence": ["n", "n", "m", "m"], "apply_rules": True})
        assert result["ghunnah_duration"] == result["ghunnah_count"] * 2

    def test_no_rules_when_disabled(self, model):
        result = model.compute({"sequence": ["n", "b", "n"], "apply_rules": False})
        assert all(r == "none" for r in result["rules_applied"])

    def test_f_ghunnah_value(self, model, default_result):
        assert default_result["f_ghunnah_hz"] == 250.0

    def test_rule_counts_dict(self, model, default_result):
        assert isinstance(default_result["rule_counts"], dict)

    # verify()
    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-530"
