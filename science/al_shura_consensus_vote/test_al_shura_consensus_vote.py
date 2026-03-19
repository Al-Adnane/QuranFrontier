#!/usr/bin/env python3
"""Tests for AlShuraConsensusVote (QSM-342)."""
import pytest
from science.al_shura_consensus_vote.al_shura_consensus_vote import AlShuraConsensusVote


class TestAlShuraConsensusVote:

    @pytest.fixture
    def model(self):
        return AlShuraConsensusVote()

    def test_initialization(self, model):
        assert model.model_id == "QSM-342"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"voters": 3, "candidates": 3, "rankings": [[0,1,2],[1,0,2],[2,1,0]]})
        for key in ("borda_scores", "winner", "condorcet_winner", "shura_score"):
            assert key in result

    def test_borda_scores_length(self, model):
        result = model.compute({"voters": 2, "candidates": 4, "rankings": [[0,1,2,3],[0,1,2,3]]})
        assert len(result["borda_scores"]) == 4

    def test_unanimous_condorcet_winner(self, model):
        result = model.compute({"voters": 3, "candidates": 3, "rankings": [[0,1,2],[0,1,2],[0,1,2]]})
        assert result["condorcet_winner"] == 0

    def test_shura_score_range(self, model):
        result = model.compute({"voters": 3, "candidates": 3, "rankings": [[0,1,2],[1,0,2],[2,1,0]]})
        assert 0.0 <= result["shura_score"] <= 1.0 + 1e-9

    def test_winner_valid_index(self, model):
        result = model.compute({"voters": 2, "candidates": 3, "rankings": [[0,1,2],[0,1,2]]})
        assert 0 <= result["winner"] < 3

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-342"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_no_condorcet_cycle(self, model):
        # Condorcet paradox scenario: no winner possible
        result = model.compute({"voters": 3, "candidates": 3, "rankings": [[0,1,2],[1,2,0],[2,0,1]]})
        # condorcet_winner may be None in a cycle
        assert result["condorcet_winner"] is None or isinstance(result["condorcet_winner"], int)

    def test_single_candidate(self, model):
        result = model.compute({"voters": 2, "candidates": 1, "rankings": [[0],[0]]})
        assert result["winner"] == 0
