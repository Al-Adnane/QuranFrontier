#!/usr/bin/env python3
"""Tests for WaqfPerpuityValuation (QSM-241)."""
import math
import pytest
from science.waqf_perpetuity_valuation.waqf_perpetuity_valuation import WaqfPerpuityValuation


class TestWaqfPerpuityValuation:

    @pytest.fixture
    def model(self):
        return WaqfPerpuityValuation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-241"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Gordon" in s or "perpetuity" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("r - g" in eq or "r-g" in eq for eq in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"annual_benefit": 1000.0, "discount_rate": 0.05,
                                "growth_rate": 0.02, "n_years": 30})
        for key in ("present_value", "perpetuity_value", "growth_adjusted_pv",
                    "sustainability_ratio", "waqf_score"):
            assert key in result

    def test_perpetuity_exceeds_finite_pv(self, model):
        result = model.compute({"annual_benefit": 1000.0, "discount_rate": 0.05,
                                "growth_rate": 0.02, "n_years": 30})
        assert result["perpetuity_value"] > result["present_value"]

    def test_gordon_growth_formula(self, model):
        # PV = C / (r - g) = 1000 / (0.05 - 0.02) = 33333.33
        result = model.compute({"annual_benefit": 1000.0, "discount_rate": 0.05,
                                "growth_rate": 0.02, "n_years": 30})
        expected = 1000.0 / (0.05 - 0.02)
        assert abs(result["perpetuity_value"] - expected) < 1e-6

    def test_waqf_score_range(self, model):
        result = model.compute({"annual_benefit": 1000.0, "discount_rate": 0.05,
                                "growth_rate": 0.02, "n_years": 30})
        assert 0.0 <= result["waqf_score"] < 1.0

    def test_higher_discount_rate_lower_perpetuity(self, model):
        r_lo = model.compute({"annual_benefit": 1000.0, "discount_rate": 0.04,
                              "growth_rate": 0.02, "n_years": 30})
        r_hi = model.compute({"annual_benefit": 1000.0, "discount_rate": 0.10,
                              "growth_rate": 0.02, "n_years": 30})
        assert r_lo["perpetuity_value"] > r_hi["perpetuity_value"]

    def test_sustainability_ratio_formula(self, model):
        result = model.compute({"annual_benefit": 1000.0, "discount_rate": 0.05,
                                "growth_rate": 0.02, "n_years": 30})
        expected_sr = result["perpetuity_value"] / (1000.0 * 100)
        assert abs(result["sustainability_ratio"] - expected_sr) < 1e-9

    def test_islamic_source(self, model):
        assert "sadaqah jariyah" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
