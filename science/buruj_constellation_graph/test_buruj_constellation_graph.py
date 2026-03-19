#!/usr/bin/env python3
"""Tests for BurujConstellationGraph (QSM-614)."""
import pytest
from science.buruj_constellation_graph.buruj_constellation_graph import BurujConstellationGraph


class TestBurujConstellationGraph:

    @pytest.fixture
    def model(self):
        return BurujConstellationGraph()

    def test_initialization(self, model):
        assert model.model_id == "QSM-614"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("n_vertices", "n_edges", "density", "mst_weight", "n_mst_edges"):
            assert key in result

    def test_mst_n_minus_one(self, model):
        result = model.compute({})
        assert result["n_mst_edges"] == result["n_vertices"] - 1

    def test_density_in_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["density"] <= 1.0

    def test_mst_weight_nonneg(self, model):
        result = model.compute({})
        assert result["mst_weight"] >= 0.0

    def test_no_edges_high_threshold_needed(self, model):
        result = model.compute({
            "stars": [[0.0, 0.0], [100.0, 100.0]],
            "threshold": 0.1,
        })
        assert result["n_edges"] == 0

    def test_full_graph_small_example(self, model):
        result = model.compute({
            "stars": [[0.0, 0.0], [0.5, 0.0], [1.0, 0.0]],
            "threshold": 2.0,
        })
        assert result["n_edges"] == 3  # complete graph of 3 nodes

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
