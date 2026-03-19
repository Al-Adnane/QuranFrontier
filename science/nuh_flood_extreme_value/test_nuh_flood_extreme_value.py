#!/usr/bin/env python3
"""Tests for NuhFloodExtremeValue (QSM-371)."""
import pytest
from science.nuh_flood_extreme_value.nuh_flood_extreme_value import NuhFloodExtremeValue


class TestNuhFloodExtremeValue:

    @pytest.fixture
    def model(self):
        return NuhFloodExtremeValue()

    def test_initialization(self, model):
        assert model.model_id == "QSM-371"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert any("Gumbel" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("F(x)" in e for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("gumbel_mu", "gumbel_beta", "100yr_level", "extreme_score", "nuh_score"):
            assert key in result

    def test_beta_positive(self, model):
        result = model.compute({"flood_levels": [1.0, 2.0, 3.0, 1.5, 2.5]})
        assert result["gumbel_beta"] > 0

    def test_100yr_exceeds_mean(self, model):
        data = [1.0, 1.5, 2.0, 1.8, 2.5, 1.3, 1.7, 2.2, 1.9, 2.8]
        result = model.compute({"flood_levels": data})
        assert result["100yr_level"] > sum(data) / len(data)

    def test_nuh_score_range(self, model):
        result = model.compute({"flood_levels": [1.0, 2.0, 3.0, 4.0, 5.0]})
        assert 0.0 <= result["nuh_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-371"
