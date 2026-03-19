#!/usr/bin/env python3
"""Tests for AlZumarClusteringGroups (QSM-339)."""
import pytest
from science.al_zumar_clustering_groups.al_zumar_clustering_groups import AlZumarClusteringGroups


class TestAlZumarClusteringGroups:

    @pytest.fixture
    def model(self):
        return AlZumarClusteringGroups()

    def test_initialization(self, model):
        assert model.model_id == "QSM-339"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"data": [[1.0], [2.0], [10.0], [11.0]], "k": 2, "seed": 42})
        for key in ("labels", "centroids", "inertia", "zumar_score"):
            assert key in result

    def test_labels_length_matches_data(self, model):
        data = [[float(i)] for i in range(10)]
        result = model.compute({"data": data, "k": 3, "seed": 0})
        assert len(result["labels"]) == 10

    def test_centroids_count(self, model):
        result = model.compute({"data": [[1.0], [2.0], [10.0], [11.0]], "k": 2, "seed": 0})
        assert len(result["centroids"]) == 2

    def test_inertia_non_negative(self, model):
        result = model.compute({"data": [[1.0], [2.0], [3.0]], "k": 2, "seed": 0})
        assert result["inertia"] >= 0.0

    def test_zumar_score_range(self, model):
        result = model.compute({"data": [[0.0], [0.1], [10.0], [10.1]], "k": 2, "seed": 7})
        assert 0.0 <= result["zumar_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-339"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_k_equals_n_zero_inertia(self, model):
        data = [[1.0], [5.0], [9.0]]
        result = model.compute({"data": data, "k": 3, "seed": 42})
        assert result["inertia"] < 1e-6

    def test_single_cluster(self, model):
        result = model.compute({"data": [[1.0], [2.0], [3.0]], "k": 1, "seed": 0})
        assert all(l == 0 for l in result["labels"])
