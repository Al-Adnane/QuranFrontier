#!/usr/bin/env python3
"""Tests for SabaTradeNetwork (QSM-334)."""
import pytest
from science.saba_trade_network.saba_trade_network import SabaTradeNetwork


class TestSabaTradeNetwork:

    @pytest.fixture
    def model(self):
        return SabaTradeNetwork()

    def test_initialization(self, model):
        assert model.model_id == "QSM-334"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("Max-flow" in e or "min-cut" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("max_flow", "bottleneck_edge", "network_efficiency", "saba_score"):
            assert key in result

    def test_simple_network(self, model):
        result = model.compute({
            "nodes": [0, 1, 2],
            "edges": [[0, 1, 5], [1, 2, 3]],
            "source": 0,
            "sink": 2,
        })
        assert abs(result["max_flow"] - 3.0) < 1e-9

    def test_max_flow_positive(self, model):
        result = model.compute({})
        assert result["max_flow"] > 0

    def test_network_efficiency_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["network_efficiency"] <= 1.0

    def test_bottleneck_is_list(self, model):
        result = model.compute({})
        assert isinstance(result["bottleneck_edge"], list)

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_parallel_paths_increase_flow(self, model):
        r1 = model.compute({
            "nodes": [0, 1, 2],
            "edges": [[0, 1, 5], [1, 2, 5]],
            "source": 0, "sink": 2,
        })
        r2 = model.compute({
            "nodes": [0, 1, 2, 3],
            "edges": [[0, 1, 5], [0, 3, 5], [1, 2, 5], [3, 2, 5]],
            "source": 0, "sink": 2,
        })
        assert r2["max_flow"] >= r1["max_flow"]
