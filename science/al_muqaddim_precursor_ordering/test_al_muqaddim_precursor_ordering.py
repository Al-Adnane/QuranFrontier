#!/usr/bin/env python3
"""Tests for AlMuqaddimPrecursorOrdering (QSM-604)."""
import pytest
from science.al_muqaddim_precursor_ordering.al_muqaddim_precursor_ordering import AlMuqaddimPrecursorOrdering


class TestAlMuqaddimPrecursorOrdering:

    @pytest.fixture
    def model(self):
        return AlMuqaddimPrecursorOrdering()

    def test_initialization(self, model):
        assert model.model_id == "QSM-604"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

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
        for key in ("topological_order", "n_nodes", "n_edges", "is_acyclic", "max_chain_length"):
            assert key in result

    def test_acyclic_dag(self, model):
        result = model.compute({"nodes": [0, 1, 2], "edges": [[0, 1], [1, 2]]})
        assert result["is_acyclic"] is True

    def test_topological_order_length(self, model):
        result = model.compute({"nodes": [0, 1, 2, 3], "edges": [[0, 1], [1, 2]]})
        assert len(result["topological_order"]) == 4

    def test_precedence_respected(self, model):
        result = model.compute({"nodes": [0, 1, 2], "edges": [[0, 1], [1, 2]]})
        order = result["topological_order"]
        assert order.index(0) < order.index(1)
        assert order.index(1) < order.index(2)

    def test_chain_length(self, model):
        result = model.compute({"nodes": [0, 1, 2, 3], "edges": [[0, 1], [1, 2], [2, 3]]})
        assert result["max_chain_length"] >= 4

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
