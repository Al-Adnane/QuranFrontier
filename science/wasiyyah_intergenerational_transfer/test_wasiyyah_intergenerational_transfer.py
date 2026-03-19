#!/usr/bin/env python3
"""Tests for WasiyyahIntergenerationalTransfer (QSM-566)."""
import pytest
from science.wasiyyah_intergenerational_transfer.wasiyyah_intergenerational_transfer import WasiyyahIntergenerationalTransfer


class TestWasiyyahIntergenerationalTransfer:

    @pytest.fixture
    def model(self):
        return WasiyyahIntergenerationalTransfer()

    def test_initialization(self, model):
        assert model.model_id == "QSM-566"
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
        for k in ("gini_initial", "gini_final", "gini_reduction",
                  "equity_score", "wealth_final"):
            assert k in r

    def test_gini_reduces(self, model):
        r = model.compute({
            "initial_wealth": [100.0, 10.0, 1.0],
            "n_generations": 3,
            "n_heirs": 3
        })
        assert r["gini_reduction"] > 0

    def test_equity_score_range(self, model):
        r = model.compute({})
        assert 0.0 <= r["equity_score"] <= 1.0

    def test_wealth_distributed(self, model):
        r = model.compute({"n_generations": 1, "n_heirs": 2})
        assert len(r["wealth_final"]) > 0

    def test_uniform_initial_gini_zero(self, model):
        r = model.compute({
            "initial_wealth": [10.0, 10.0, 10.0],
            "n_generations": 1, "n_heirs": 1
        })
        assert abs(r["gini_initial"]) < 1e-9

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
