#!/usr/bin/env python3
"""Tests for TaHaLeadershipDynamics (QSM-320)."""
import pytest
from science.ta_ha_leadership_dynamics.ta_ha_leadership_dynamics import TaHaLeadershipDynamics


class TestTaHaLeadershipDynamics:

    @pytest.fixture
    def model(self):
        return TaHaLeadershipDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-320"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("dE/dt" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"leadership_param": 0.5, "delegation_ratio": 0.3, "n_followers": 10})
        for key in ("effectiveness", "bifurcation_detected", "delegation_benefit", "ta_ha_score"):
            assert key in result

    def test_effectiveness_non_negative(self, model):
        result = model.compute({"leadership_param": 0.5, "delegation_ratio": 0.3, "n_followers": 5})
        assert result["effectiveness"] >= 0.0

    def test_delegation_increases_effectiveness(self, model):
        r1 = model.compute({"leadership_param": 1.0, "delegation_ratio": 0.0, "n_followers": 1})
        r2 = model.compute({"leadership_param": 1.0, "delegation_ratio": 0.5, "n_followers": 10})
        assert r2["effectiveness"] >= r1["effectiveness"]

    def test_ta_ha_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["ta_ha_score"] <= 1.0

    def test_bifurcation_is_bool(self, model):
        result = model.compute({"leadership_param": -0.1, "delegation_ratio": 0.8, "n_followers": 5})
        assert isinstance(result["bifurcation_detected"], bool)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_negative_mu_zero_delegation(self, model):
        result = model.compute({"leadership_param": -2.0, "delegation_ratio": 0.0, "n_followers": 1})
        assert result["effectiveness"] == 0.0
