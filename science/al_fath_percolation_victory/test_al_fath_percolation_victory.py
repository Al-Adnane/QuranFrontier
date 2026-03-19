#!/usr/bin/env python3
"""Tests for AlFathPercolationVictory (QSM-348)."""
import pytest
from science.al_fath_percolation_victory.al_fath_percolation_victory import AlFathPercolationVictory


class TestAlFathPercolationVictory:

    @pytest.fixture
    def model(self):
        return AlFathPercolationVictory()

    def test_initialization(self, model):
        assert model.model_id == "QSM-348"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"grid_size": 10, "occupation_prob": 0.6, "seed": 42})
        for key in ("has_spanning_cluster", "cluster_size", "percolation_prob", "fath_score"):
            assert key in result

    def test_high_occupation_spans(self, model):
        result = model.compute({"grid_size": 20, "occupation_prob": 0.99, "seed": 0})
        assert result["has_spanning_cluster"] is True

    def test_zero_occupation_no_spanning(self, model):
        result = model.compute({"grid_size": 10, "occupation_prob": 0.0, "seed": 0})
        assert result["has_spanning_cluster"] is False
        assert result["cluster_size"] == 0

    def test_fath_score_range(self, model):
        result = model.compute({"grid_size": 10, "occupation_prob": 0.6, "seed": 7})
        assert 0.0 <= result["fath_score"] <= 1.0

    def test_cluster_size_non_negative(self, model):
        result = model.compute({"grid_size": 8, "occupation_prob": 0.4, "seed": 1})
        assert result["cluster_size"] >= 0

    def test_percolation_prob_stored(self, model):
        result = model.compute({"grid_size": 5, "occupation_prob": 0.75, "seed": 0})
        assert abs(result["percolation_prob"] - 0.75) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-348"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_cluster_size_le_grid_total(self, model):
        N = 8
        result = model.compute({"grid_size": N, "occupation_prob": 0.7, "seed": 5})
        assert result["cluster_size"] <= N * N
