#!/usr/bin/env python3
"""Tests for RujuReturnCycle (QSM-558)."""
import pytest
from science.ruju_return_cycle.ruju_return_cycle import RujuReturnCycle


class TestRujuReturnCycle:

    @pytest.fixture
    def model(self):
        return RujuReturnCycle()

    def test_initialization(self, model):
        assert model.model_id == "QSM-558"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        r = model.compute({})
        for k in ("carnot_efficiency", "work_net", "Q_cold",
                  "delta_S_cycle", "ruju_score"):
            assert k in r

    def test_carnot_efficiency_range(self, model):
        r = model.compute({"T_hot": 600.0, "T_cold": 300.0})
        assert 0.0 < r["carnot_efficiency"] < 1.0

    def test_carnot_efficiency_value(self, model):
        r = model.compute({"T_hot": 600.0, "T_cold": 300.0})
        assert abs(r["carnot_efficiency"] - 0.5) < 1e-9

    def test_work_net_positive(self, model):
        r = model.compute({"T_hot": 600.0, "T_cold": 300.0, "Q_hot": 1000.0})
        assert r["work_net"] > 0

    def test_delta_s_near_zero_ideal(self, model):
        r = model.compute({"T_hot": 600.0, "T_cold": 300.0, "Q_hot": 1000.0})
        assert abs(r["delta_S_cycle"]) < 1e-9

    def test_ruju_score_range(self, model):
        r = model.compute({})
        assert 0.0 < r["ruju_score"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
