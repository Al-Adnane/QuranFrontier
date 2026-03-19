#!/usr/bin/env python3
"""Tests for AlTaghabunMutualGame (QSM-364)."""
import pytest
from science.al_taghabun_mutual_game.al_taghabun_mutual_game import AlTaghabunMutualGame


class TestAlTaghabunMutualGame:

    @pytest.fixture
    def model(self):
        return AlTaghabunMutualGame()

    def test_initialization(self, model):
        assert model.model_id == "QSM-364"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert any("Nash" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("nash_eq", "social_optimum", "price_of_anarchy", "taghabun_score"):
            assert key in result

    def test_prisoners_dilemma_nash(self, model):
        result = model.compute({
            "player_strategies": [2, 2],
            "payoff_matrix": [
                [[-1, -1], [-3, 0]],
                [[0, -3], [-2, -2]],
            ],
        })
        assert [1, 1] in result["nash_eq"]

    def test_poa_at_least_one(self, model):
        result = model.compute({})
        assert result["price_of_anarchy"] >= 1.0

    def test_taghabun_score_range(self, model):
        result = model.compute({})
        assert 0.0 < result["taghabun_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-364"
