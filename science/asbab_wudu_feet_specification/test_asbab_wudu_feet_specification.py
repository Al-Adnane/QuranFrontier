#!/usr/bin/env python3
"""Tests for AsbabWuduFeetSpecification (QSM-747)."""
import pytest
from science.asbab_wudu_feet_specification.asbab_wudu_feet_specification import (
    AsbabWuduFeetSpecification,
)


class TestAsbabWuduFeetSpecification:

    @pytest.fixture
    def model(self):
        return AsbabWuduFeetSpecification()

    def test_initialization(self, model):
        assert model.model_id == "QSM-747"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "المائدة" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"grammatical_reading": "nasb", "wearing_khuff": False})
        for key in ("action", "water_amount_ml", "covering_detail", "ruling"):
            assert key in result

    def test_nasb_no_khuff_wash(self, model):
        result = model.compute({"grammatical_reading": "nasb", "wearing_khuff": False})
        assert result["action"] == "wash"
        assert result["water_amount_ml"] == 300.0

    def test_jarr_wipe(self, model):
        result = model.compute({"grammatical_reading": "jarr", "wearing_khuff": False})
        assert result["action"] == "wipe"
        assert result["water_amount_ml"] == 10.0

    def test_khuff_overrides_to_wipe(self, model):
        result = model.compute({"grammatical_reading": "nasb", "wearing_khuff": True})
        assert result["action"] == "wipe"

    def test_covering_detail_matches_khuff(self, model):
        result = model.compute({"wearing_khuff": True})
        assert result["covering_detail"] is True

    def test_ruling_contains_reading(self, model):
        result = model.compute({"grammatical_reading": "nasb", "madhab": "hanbali"})
        assert "nasb" in result["ruling"]
        assert "hanbali" in result["ruling"]

    def test_wash_uses_more_water(self, model):
        r_wash = model.compute({"grammatical_reading": "nasb", "wearing_khuff": False})
        r_wipe = model.compute({"grammatical_reading": "jarr", "wearing_khuff": False})
        assert r_wash["water_amount_ml"] > r_wipe["water_amount_ml"]

    def test_invalid_reading_defaults_to_nasb(self, model):
        result = model.compute({"grammatical_reading": "unknown"})
        assert result["action"] == "wash"

    def test_verify(self, model):
        assert model.verify()["valid"] is True
