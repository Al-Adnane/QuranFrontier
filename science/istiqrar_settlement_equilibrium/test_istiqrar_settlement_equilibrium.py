#!/usr/bin/env python3
"""Tests for IstiqrarSettlementEquilibrium (QSM-539)."""
import pytest
from science.istiqrar_settlement_equilibrium.istiqrar_settlement_equilibrium import (
    IstiqrarSettlementEquilibrium,
)


class TestIstiqrarSettlementEquilibrium:

    @pytest.fixture
    def model(self):
        return IstiqrarSettlementEquilibrium()

    def test_initialization(self, model):
        assert model.model_id == "QSM-539"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures_count(self, model):
        assert len(model.get_mathematical_structures()) >= 3

    def test_key_equations_count(self, model):
        assert len(model.get_key_equations()) >= 2

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("N_next", "P_next", "dNdt", "dPdt", "implantation_ok"):
            assert key in result

    def test_low_immune_allows_growth(self, model):
        result = model.compute({"N0": 0.01, "P0": 0.01, "r": 2.0, "alpha": 0.5})
        assert result["implantation_ok"] is True

    def test_high_immune_rejects(self, model):
        result = model.compute({"N0": 0.01, "P0": 10.0, "r": 0.5, "alpha": 2.0})
        assert result["implantation_ok"] is False

    def test_N_next_nonneg(self, model):
        result = model.compute({"N0": 0.0})
        assert result["N_next"] >= 0.0

    def test_P_next_nonneg(self, model):
        result = model.compute({})
        assert result["P_next"] >= 0.0

    def test_zero_embryo_no_growth(self, model):
        result = model.compute({"N0": 0.0, "P0": 1.0})
        assert abs(result["dNdt"]) < 1e-9

    def test_growth_rate_effect(self, model):
        r1 = model.compute({"N0": 0.1, "P0": 0.0, "r": 1.0, "K": 1.0})
        r2 = model.compute({"N0": 0.1, "P0": 0.0, "r": 3.0, "K": 1.0})
        assert r2["dNdt"] > r1["dNdt"]

    def test_default_inputs(self, model):
        result = model.compute({})
        assert isinstance(result["implantation_ok"], bool)

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-539"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
