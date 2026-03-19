#!/usr/bin/env python3
"""Tests for HusnKhuluqRepeatedGame (QSM-437)."""
import pytest
from science.husn_khuluq_repeated_game.husn_khuluq_repeated_game import HusnKhuluqRepeatedGame


class TestHusnKhuluqRepeatedGame:

    @pytest.fixture
    def model(self):
        return HusnKhuluqRepeatedGame()

    def test_initialization(self, model):
        assert model.model_id == "QSM-437"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Nash" in s or "tit" in s.lower() or "discount" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_rounds": 10, "strategy": "tit_for_tat",
                                 "opponent_strategy": "tit_for_tat"})
        for key in ("total_payoff", "cooperation_rate", "is_nash", "khuluq_score"):
            assert key in result

    def test_mutual_cooperation_rate(self, model):
        result = model.compute({"n_rounds": 20, "strategy": "always_cooperate",
                                 "opponent_strategy": "always_cooperate"})
        assert result["cooperation_rate"] == 1.0

    def test_mutual_defection_rate(self, model):
        result = model.compute({"n_rounds": 10, "strategy": "always_defect",
                                 "opponent_strategy": "always_defect"})
        assert result["cooperation_rate"] == 0.0

    def test_tft_is_nash(self, model):
        result = model.compute({"n_rounds": 10, "strategy": "tit_for_tat",
                                 "opponent_strategy": "tit_for_tat"})
        assert result["is_nash"] is True

    def test_khuluq_score_range(self, model):
        result = model.compute({"n_rounds": 15, "strategy": "tit_for_tat",
                                 "opponent_strategy": "always_cooperate"})
        assert 0.0 <= result["khuluq_score"] <= 1.0

    def test_total_payoff_positive(self, model):
        result = model.compute({"n_rounds": 5, "strategy": "always_cooperate",
                                 "opponent_strategy": "always_cooperate"})
        assert result["total_payoff"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-437"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Hadith" in model.islamic_source
