#!/usr/bin/env python3
"""Tests for ShuaybTradeEthics (QSM-654)."""
import pytest
from science.shuayb_trade_ethics.shuayb_trade_ethics import ShuaybTradeEthics


class TestShuaybTradeEthics:

    @pytest.fixture
    def model(self):
        return ShuaybTradeEthics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-654"
        assert model.name is not None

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
        for key in ("social_welfare", "cheating_gain", "is_incentive_compatible"):
            assert key in result

    def test_honest_zero_gain(self, model):
        G = model.cheating_gain(1.0, 1.0, 5.0)
        assert G == 0.0

    def test_high_penalty_ic(self, model):
        G = model.cheating_gain(1.0, 0.8, 5.0)
        assert model.is_incentive_compatible(G, 100.0)

    def test_welfare_sum(self, model):
        W = model.social_welfare([10.0, 8.0, 6.0])
        assert abs(W - 24.0) < 1e-9

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
