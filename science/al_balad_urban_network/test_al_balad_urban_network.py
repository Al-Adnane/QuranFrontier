#!/usr/bin/env python3
"""Tests for AlBaladUrbanNetwork (QSM-390)."""
import pytest
from science.al_balad_urban_network.al_balad_urban_network import AlBaladUrbanNetwork


class TestAlBaladUrbanNetwork:

    @pytest.fixture
    def model(self):
        return AlBaladUrbanNetwork()

    def test_initialization(self, model):
        assert model.model_id == "QSM-390"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("betweenness" in s.lower() or "centrality" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_nodes": 5, "edge_prob": 0.5, "seed": 1})
        for key in ("betweenness", "clustering_coeff", "avg_path_length", "balad_score"):
            assert key in result

    def test_betweenness_length(self, model):
        result = model.compute({"n_nodes": 7, "edge_prob": 0.4, "seed": 42})
        assert len(result["betweenness"]) == 7

    def test_clustering_coeff_range(self, model):
        result = model.compute({"n_nodes": 6, "edge_prob": 0.5, "seed": 0})
        assert 0.0 <= result["clustering_coeff"] <= 1.0

    def test_avg_path_length_positive(self, model):
        result = model.compute({"n_nodes": 8, "edge_prob": 0.6, "seed": 5})
        assert result["avg_path_length"] >= 0.0

    def test_balad_score_range(self, model):
        result = model.compute({"n_nodes": 6, "edge_prob": 0.4, "seed": 3})
        assert 0.0 <= result["balad_score"] <= 1.0

    def test_complete_graph_path_length_1(self, model):
        result = model.compute({"n_nodes": 5, "edge_prob": 1.0, "seed": 0})
        assert abs(result["avg_path_length"] - 1.0) < 0.01

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-390"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "90" in model.islamic_source
