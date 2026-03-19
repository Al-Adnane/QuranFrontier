#!/usr/bin/env python3
"""Tests for ShuraCondorcetGovernance (QSM-529)."""
import pytest
from science.shura_condorcet_governance.shura_condorcet_governance import ShuraCondorcetGovernance


class TestShuraCondorcetGovernance:

    @pytest.fixture
    def model(self):
        return ShuraCondorcetGovernance()

    @pytest.fixture
    def default_result(self, model):
        return model.compute({
            "n_voters": 7,
            "n_alternatives": 3,
            "preference_profiles": [
                [0, 1, 2], [0, 2, 1], [1, 0, 2],
                [1, 2, 0], [2, 0, 1], [2, 1, 0], [0, 1, 2],
            ],
        })

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-529"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Condorcet" in s or "Borda" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_result):
        for key in ("pairwise_matrix", "condorcet_winner", "condorcet_paradox",
                    "condorcet_cycles", "borda_scores", "borda_winner",
                    "majority_threshold", "shura_decision"):
            assert key in default_result

    def test_pairwise_matrix_shape(self, model, default_result):
        m = default_result["pairwise_matrix"]
        assert len(m) == 3
        assert all(len(row) == 3 for row in m)

    def test_pairwise_diagonal_zero(self, model, default_result):
        m = default_result["pairwise_matrix"]
        for i in range(3):
            assert m[i][i] == 0

    def test_pairwise_complement(self, model, default_result):
        # M[i][j] + M[j][i] == n_voters for i != j
        m = default_result["pairwise_matrix"]
        for i in range(3):
            for j in range(3):
                if i != j:
                    assert m[i][j] + m[j][i] == 7

    def test_majority_threshold(self, model, default_result):
        assert default_result["majority_threshold"] == 4

    def test_borda_scores_length(self, model, default_result):
        assert len(default_result["borda_scores"]) == 3

    def test_borda_scores_non_negative(self, model, default_result):
        assert all(s >= 0 for s in default_result["borda_scores"])

    def test_condorcet_winner_clear_majority(self, model):
        # 5 out of 7 prefer option 0 first
        profiles = [[0, 1, 2]] * 5 + [[1, 0, 2]] * 2
        result = model.compute({"n_voters": 7, "n_alternatives": 3,
                                  "preference_profiles": profiles})
        assert result["condorcet_winner"] == 0

    def test_condorcet_paradox_cycle(self, model):
        # Classic 3-voter Condorcet cycle
        profiles = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
        result = model.compute({"n_voters": 3, "n_alternatives": 3,
                                  "preference_profiles": profiles})
        assert result["condorcet_paradox"] is True

    def test_shura_decision_is_winner(self, model):
        profiles = [[0, 1, 2]] * 5 + [[1, 0, 2]] * 2
        result = model.compute({"n_voters": 7, "n_alternatives": 3,
                                  "preference_profiles": profiles})
        assert result["shura_decision"] == result["condorcet_winner"]

    def test_shura_decision_uses_borda_on_paradox(self, model):
        profiles = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
        result = model.compute({"n_voters": 3, "n_alternatives": 3,
                                  "preference_profiles": profiles})
        assert result["shura_decision"] == result["borda_winner"]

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
        assert result["model_id"] == "QSM-529"
