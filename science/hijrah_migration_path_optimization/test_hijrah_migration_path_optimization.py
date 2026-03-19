#!/usr/bin/env python3
"""Test suite for hijrah_migration_path_optimization module."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
import pytest
from science.hijrah_migration_path_optimization.hijrah_migration_path_optimization import HijrahMigrationPathOptimization


class TestHijrahMigrationPathOptimization:
    @pytest.fixture
    def model(self):
        return HijrahMigrationPathOptimization()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-092"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert any("Dijkstra" in s or "graph" in s.lower() for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert any("Dijkstra" in e for e in equations)

    def test_compute_empty(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "optimal_path" in result
        assert "total_cost" in result
        assert "alternatives" in result
        assert "hijrah_optimality" in result

    def test_compute_default_path(self, model):
        result = model.compute({})
        assert result["optimal_path"] is not None
        assert isinstance(result["optimal_path"], list)
        assert len(result["optimal_path"]) >= 2

    def test_simple_path(self, model):
        result = model.compute({
            "nodes": ["A", "B"],
            "edges": [("A", "B", 5.0)],
            "start": "A",
            "end": "B",
        })
        assert result["total_cost"] == 5.0
        assert result["optimal_path"] == ["A", "B"]

    def test_shorter_path_preferred(self, model):
        result = model.compute({
            "nodes": ["A", "B", "C"],
            "edges": [("A", "C", 10.0), ("A", "B", 2.0), ("B", "C", 3.0)],
            "start": "A",
            "end": "C",
        })
        assert result["total_cost"] == 5.0
        assert "B" in result["optimal_path"]

    def test_disconnected_graph(self, model):
        result = model.compute({
            "nodes": ["X", "Y"],
            "edges": [],
            "start": "X",
            "end": "Y",
        })
        assert result["optimal_path"] is None

    def test_hijrah_optimality_bounded(self, model):
        result = model.compute({})
        assert 0.0 <= result["hijrah_optimality"] <= 1.0

    def test_alternatives_returned(self, model):
        result = model.compute({
            "nodes": ["A", "B", "C", "D"],
            "edges": [
                ("A", "B", 1.0), ("B", "D", 1.0),
                ("A", "C", 2.0), ("C", "D", 2.0),
            ],
            "start": "A",
            "end": "D",
        })
        assert isinstance(result["alternatives"], list)

    def test_constraints_respected(self, model):
        result = model.compute({
            "nodes": ["A", "B", "C"],
            "edges": [("A", "B", 1.0), ("B", "C", 1.0)],
            "start": "A",
            "end": "C",
            "constraints": {"required_nodes": ["B"]},
        })
        assert result["hijrah_optimality"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert isinstance(result["checks"], list)

    def test_islamic_grounding(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 10
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"
