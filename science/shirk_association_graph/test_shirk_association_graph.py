#!/usr/bin/env python3
"""Tests for ShirkAssociationGraph (QSM-557)."""
import pytest
from science.shirk_association_graph.shirk_association_graph import ShirkAssociationGraph


class TestShirkAssociationGraph:

    @pytest.fixture
    def model(self):
        return ShirkAssociationGraph()

    def test_initialization(self, model):
        assert model.model_id == "QSM-557"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("DAG" in s or "dag" in s.lower() for s in structs)

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        r = model.compute({})
        for k in ("n_nodes", "n_edges", "has_cycle", "is_tree",
                  "tawhid_score", "is_dag"):
            assert k in r

    def test_tree_no_cycle(self, model):
        r = model.compute({"n_nodes": 4, "edges": [[0, 1], [0, 2], [1, 3]]})
        assert r["is_tree"] is True
        assert r["has_cycle"] is False

    def test_cycle_detected(self, model):
        r = model.compute({"n_nodes": 3, "edges": [[0, 1], [1, 2], [2, 0]]})
        assert r["has_cycle"] is True
        assert r["is_dag"] is False

    def test_tawhid_score_tree(self, model):
        r = model.compute({"n_nodes": 4, "edges": [[0, 1], [0, 2], [1, 3]]})
        assert abs(r["tawhid_score"] - 1.0) < 1e-9

    def test_tawhid_score_reduced_with_cycle(self, model):
        r = model.compute({"n_nodes": 3, "edges": [[0, 1], [1, 2], [2, 0]]})
        assert r["tawhid_score"] < 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
