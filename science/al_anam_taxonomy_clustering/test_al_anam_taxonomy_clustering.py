#!/usr/bin/env python3
"""Tests for AlAnamTaxonomyClustering (QSM-306)."""
import pytest
from science.al_anam_taxonomy_clustering.al_anam_taxonomy_clustering import AlAnamTaxonomyClustering


class TestAlAnamTaxonomyClustering:

    @pytest.fixture
    def model(self):
        return AlAnamTaxonomyClustering()

    def test_initialization(self, model):
        assert model.model_id == "QSM-306"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("cluster" in s.lower() or "k-means" in s.lower() or "J" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("cluster_labels", "inertia", "silhouette_approx", "taxonomy_score"):
            assert key in result

    def test_labels_count_matches_points(self, model):
        pts = [[0, 0], [1, 0], [5, 5], [6, 5], [10, 0]]
        result = model.compute({"points": pts, "n_clusters": 2})
        assert len(result["cluster_labels"]) == len(pts)

    def test_inertia_nonneg(self, model):
        result = model.compute({})
        assert result["inertia"] >= 0.0

    def test_taxonomy_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["taxonomy_score"] <= 1.0

    def test_single_cluster(self, model):
        pts = [[0, 0], [1, 1], [2, 2]]
        result = model.compute({"points": pts, "n_clusters": 1})
        assert all(lbl == 0 for lbl in result["cluster_labels"])

    def test_well_separated_low_inertia(self, model):
        pts = [[0, 0], [0.1, 0], [100, 100], [100.1, 100]]
        result = model.compute({"points": pts, "n_clusters": 2})
        assert result["inertia"] < 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-306"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_default_compute(self, model):
        result = model.compute({})
        assert len(result["cluster_labels"]) == 9

    def test_k_capped_at_n(self, model):
        pts = [[0, 0], [1, 1]]
        result = model.compute({"points": pts, "n_clusters": 10})
        assert len(result["cluster_labels"]) == 2
