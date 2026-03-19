#!/usr/bin/env python3
"""Tests for AlMaarijLadderGraph (QSM-370)."""
import pytest
from science.al_maarij_ladder_graph.al_maarij_ladder_graph import AlMaarijLadderGraph


class TestAlMaarijLadderGraph:

    @pytest.fixture
    def model(self):
        return AlMaarijLadderGraph()

    def test_initialization(self, model):
        assert model.model_id == "QSM-370"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert any("ladder" in s.lower() or "Ladder" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("diameter" in e for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_rungs": 4})
        for key in ("diameter", "n_nodes", "avg_path_length", "maarij_score"):
            assert key in result

    def test_n_nodes_is_2n_rungs(self, model):
        for n in [3, 5, 8]:
            result = model.compute({"n_rungs": n})
            assert result["n_nodes"] == 2 * n

    def test_diameter_equals_n_rungs(self, model):
        result = model.compute({"n_rungs": 6})
        assert result["diameter"] == 6

    def test_avg_path_length_positive(self, model):
        result = model.compute({"n_rungs": 5})
        assert result["avg_path_length"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-370"
