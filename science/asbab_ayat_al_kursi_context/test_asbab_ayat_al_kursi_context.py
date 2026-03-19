#!/usr/bin/env python3
"""Tests for AsbabAyatAlKursiContext (QSM-758)."""
import math
import pytest
from science.asbab_ayat_al_kursi_context.asbab_ayat_al_kursi_context import (
    AsbabAyatAlKursiContext,
)


class TestAsbabAyatAlKursiContext:

    @pytest.fixture
    def model(self):
        return AsbabAyatAlKursiContext()

    def test_initialization(self, model):
        assert model.model_id == "QSM-758"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "البقرة" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"attributes_count": 10, "words": 50})
        for key in ("info_density", "attribute_entropy", "theological_completeness", "ajr_multiplier"):
            assert key in result

    def test_info_density_positive(self, model):
        result = model.compute({"attributes_count": 10, "words": 50})
        assert result["info_density"] > 0.0

    def test_info_density_formula(self, model):
        result = model.compute({"attributes_count": 10, "words": 50})
        assert abs(result["info_density"] - 10/50) < 1e-9

    def test_attribute_entropy_formula(self, model):
        result = model.compute({"attributes_count": 8})
        assert abs(result["attribute_entropy"] - math.log2(8)) < 1e-9

    def test_completeness_at_10_attributes(self, model):
        result = model.compute({"attributes_count": 10})
        assert result["theological_completeness"] == 1.0

    def test_completeness_capped_at_one(self, model):
        result = model.compute({"attributes_count": 20})
        assert result["theological_completeness"] == 1.0

    def test_completeness_below_one_with_fewer(self, model):
        result = model.compute({"attributes_count": 5})
        assert result["theological_completeness"] == 0.5

    def test_ajr_multiplier_scales_with_repetition(self, model):
        r1 = model.compute({"attributes_count": 10, "repetition_factor": 1.0})
        r2 = model.compute({"attributes_count": 10, "repetition_factor": 3.0})
        assert r2["ajr_multiplier"] > r1["ajr_multiplier"]

    def test_more_attributes_higher_entropy(self, model):
        r1 = model.compute({"attributes_count": 5})
        r2 = model.compute({"attributes_count": 10})
        assert r2["attribute_entropy"] > r1["attribute_entropy"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True
