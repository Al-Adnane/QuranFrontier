#!/usr/bin/env python3
"""Tests for SabiqunRankOrdering (QSM-560)."""
import pytest
from science.sabiqun_rank_ordering.sabiqun_rank_ordering import SabiqunRankOrdering


class TestSabiqunRankOrdering:

    @pytest.fixture
    def model(self):
        return SabiqunRankOrdering()

    def test_initialization(self, model):
        assert model.model_id == "QSM-560"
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
        for k in ("return_level_top_k", "exceedance_prob", "sabiqun_fraction",
                  "gev_cdf_threshold", "elite_return_period"):
            assert k in r

    def test_sabiqun_fraction_range(self, model):
        r = model.compute({"n_souls": 1000, "top_k": 10})
        assert 0.0 < r["sabiqun_fraction"] < 1.0

    def test_sabiqun_fraction_value(self, model):
        r = model.compute({"n_souls": 1000, "top_k": 10})
        assert abs(r["sabiqun_fraction"] - 0.01) < 1e-9

    def test_exceedance_prob_range(self, model):
        r = model.compute({})
        assert 0.0 <= r["exceedance_prob"] <= 1.0

    def test_gev_cdf_range(self, model):
        r = model.compute({})
        assert 0.0 <= r["gev_cdf_threshold"] <= 1.0

    def test_return_level_reasonable(self, model):
        r = model.compute({"mu": 0.0, "sigma": 1.0, "xi": 0.1, "n_souls": 100, "top_k": 1})
        assert r["return_level_top_k"] > 0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
