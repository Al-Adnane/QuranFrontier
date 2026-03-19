#!/usr/bin/env python3
"""Tests for AlHashrExileDynamics (QSM-359)."""
import pytest
from science.al_hashr_exile_dynamics.al_hashr_exile_dynamics import AlHashrExileDynamics


class TestAlHashrExileDynamics:

    @pytest.fixture
    def model(self):
        return AlHashrExileDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-359"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_required_keys(self, model):
        result = model.compute({"n_agents": 10, "exits": 2, "area_m2": 100.0, "n_steps": 50})
        for key in ("evacuation_time", "throughput", "congestion_factor", "hashr_score"):
            assert key in result

    def test_evacuation_time_positive(self, model):
        result = model.compute({"n_agents": 20, "exits": 2, "n_steps": 100})
        assert result["evacuation_time"] > 0

    def test_throughput_non_negative(self, model):
        result = model.compute({"n_agents": 10, "exits": 1, "n_steps": 50})
        assert result["throughput"] >= 0

    def test_more_exits_faster(self, model):
        r1 = model.compute({"n_agents": 30, "exits": 1, "area_m2": 100.0, "n_steps": 300, "seed": 42})
        r2 = model.compute({"n_agents": 30, "exits": 4, "area_m2": 100.0, "n_steps": 300, "seed": 42})
        # More exits should generally give higher throughput
        assert r2["throughput"] >= r1["throughput"] or r2["evacuation_time"] <= r1["evacuation_time"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-359"
