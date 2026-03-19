#!/usr/bin/env python3
"""Tests for WuduAblutionDagSort (QSM-203)."""
import pytest
from science.wudu_ablution_dag_sort.wudu_ablution_dag_sort import WuduAblutionDagSort


class TestWuduAblutionDagSort:

    @pytest.fixture
    def model(self):
        return WuduAblutionDagSort()

    def test_initialization(self, model):
        assert model.model_id == "QSM-203"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("DAG" in s or "acyclic" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({})
        for key in ("order", "n_nodes", "n_edges", "valid_sequence", "wudu_score"):
            assert key in result

    def test_default_graph_valid(self, model):
        result = model.compute({})
        assert result["valid_sequence"] is True
        assert result["wudu_score"] == 1.0

    def test_default_graph_node_count(self, model):
        result = model.compute({})
        # niyyah, face, right_hand, left_hand, head, right_foot, left_foot = 7
        assert result["n_nodes"] == 7

    def test_order_contains_all_nodes(self, model):
        result = model.compute({})
        assert len(result["order"]) == result["n_nodes"]

    def test_topological_constraint(self, model):
        result = model.compute({})
        order = result["order"]
        pos = {node: i for i, node in enumerate(order)}
        graph = model.DEFAULT_GRAPH
        for u, neighbours in graph.items():
            for v in neighbours:
                assert pos[u] < pos[v], f"{u} must precede {v}"

    def test_cyclic_graph_invalid(self, model):
        cyclic = {"a": ["b"], "b": ["a"]}
        result = model.compute({"graph": cyclic})
        assert result["valid_sequence"] is False
        assert result["wudu_score"] == 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
