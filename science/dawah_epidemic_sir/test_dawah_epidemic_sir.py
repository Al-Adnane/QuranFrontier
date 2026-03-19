#!/usr/bin/env python3
"""Tests for DawahEpidemicSir (QSM-247)."""
import math
import pytest
from science.dawah_epidemic_sir.dawah_epidemic_sir import DawahEpidemicSir


class TestDawahEpidemicSir:

    @pytest.fixture
    def model(self):
        return DawahEpidemicSir()

    def test_initialization(self, model):
        assert model.model_id == "QSM-247"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("SIR" in s or "dS/dt" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("R₀" in eq or "beta" in eq for eq in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"S0": 0.99, "I0": 0.01, "R0": 0.0,
                                "beta": 0.3, "gamma": 0.1, "n_days": 100})
        for key in ("S_final", "I_peak", "R_final", "basic_reproduction_number",
                    "herd_immunity_threshold", "dawah_score"):
            assert key in result

    def test_basic_reproduction_number(self, model):
        result = model.compute({"S0": 0.99, "I0": 0.01, "R0": 0.0,
                                "beta": 0.3, "gamma": 0.1, "n_days": 1})
        assert abs(result["basic_reproduction_number"] - 3.0) < 1e-6

    def test_herd_immunity_threshold(self, model):
        result = model.compute({"S0": 0.99, "I0": 0.01, "R0": 0.0,
                                "beta": 0.3, "gamma": 0.1, "n_days": 1})
        expected_hit = 1.0 - 1.0 / 3.0
        assert abs(result["herd_immunity_threshold"] - expected_hit) < 1e-6

    def test_spread_occurs(self, model):
        result = model.compute({"S0": 0.99, "I0": 0.01, "R0": 0.0,
                                "beta": 0.3, "gamma": 0.1, "n_days": 200})
        assert result["R_final"] > 0.0

    def test_non_negative_compartments(self, model):
        result = model.compute({"S0": 0.99, "I0": 0.01, "R0": 0.0,
                                "beta": 0.3, "gamma": 0.1, "n_days": 200})
        assert result["S_final"] >= 0.0
        assert result["R_final"] >= 0.0
        assert result["I_peak"] >= 0.0

    def test_dawah_score_range(self, model):
        result = model.compute({"S0": 0.99, "I0": 0.01, "R0": 0.0,
                                "beta": 0.3, "gamma": 0.1, "n_days": 200})
        assert 0.0 <= result["dawah_score"] < 1.0

    def test_higher_beta_more_spread(self, model):
        r_lo = model.compute({"S0": 0.99, "I0": 0.01, "R0": 0.0,
                              "beta": 0.1, "gamma": 0.1, "n_days": 200})
        r_hi = model.compute({"S0": 0.99, "I0": 0.01, "R0": 0.0,
                              "beta": 0.5, "gamma": 0.1, "n_days": 200})
        assert r_hi["R_final"] > r_lo["R_final"]

    def test_islamic_source(self, model):
        assert "dawah" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)
