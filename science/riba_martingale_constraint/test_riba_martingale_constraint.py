#!/usr/bin/env python3
"""Tests for RibaMartingaleConstraint (QSM-245)."""
import pytest
from science.riba_martingale_constraint.riba_martingale_constraint import RibaMartingaleConstraint


class TestRibaMartingaleConstraint:

    @pytest.fixture
    def model(self):
        return RibaMartingaleConstraint()

    def test_initialization(self, model):
        assert model.model_id == "QSM-245"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("martingale" in s.lower() or "Martingale" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"prices": [100.0, 101.0, 100.5], "risk_free_rate": 0.0})
        for key in ("is_martingale", "drift", "arbitrage_opportunity",
                    "risk_premium", "riba_score"):
            assert key in result

    def test_constant_prices_are_martingale(self, model):
        result = model.compute({"prices": [100.0, 100.0, 100.0, 100.0], "risk_free_rate": 0.0})
        assert result["is_martingale"] is True
        assert result["riba_score"] == 1.0

    def test_strong_trend_not_martingale(self, model):
        result = model.compute({"prices": [100.0, 200.0, 300.0, 400.0], "risk_free_rate": 0.0})
        assert result["is_martingale"] is False
        assert result["riba_score"] == 0.0

    def test_arbitrage_complement(self, model):
        result = model.compute({"prices": [100.0, 100.0, 100.0], "risk_free_rate": 0.0})
        assert result["arbitrage_opportunity"] == (not result["is_martingale"])

    def test_riba_score_binary(self, model):
        r1 = model.compute({"prices": [100.0, 100.0], "risk_free_rate": 0.0})
        r2 = model.compute({"prices": [10.0, 100.0, 1000.0], "risk_free_rate": 0.0})
        assert r1["riba_score"] in (0.0, 1.0)
        assert r2["riba_score"] in (0.0, 1.0)

    def test_zero_drift_constant(self, model):
        result = model.compute({"prices": [50.0, 50.0, 50.0], "risk_free_rate": 0.0})
        assert abs(result["drift"]) < 1e-9

    def test_islamic_source(self, model):
        assert "2:275" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)
