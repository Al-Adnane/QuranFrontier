#!/usr/bin/env python3
"""Tests for Ayah1666MilkProductionPathway (QSM-821)."""
import pytest
from science.ayah_16_66_milk_production_pathway.ayah_16_66_milk_production_pathway import Ayah1666MilkProductionPathway


class TestAyah1666MilkProductionPathway:

    @pytest.fixture
    def model(self):
        return Ayah1666MilkProductionPathway()

    def test_initialization(self, model):
        assert model.model_id == "QSM-821"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"feed_kg": 10.0})
        for key in ("milk_volume_liters", "fat_percent", "protein_percent", "purity_index"):
            assert key in result

    def test_milk_volume_positive(self, model):
        result = model.compute({"feed_kg": 10.0, "digestion_efficiency": 0.65,
                                "blood_absorption_rate": 0.80, "mammary_filtration": 0.90})
        assert result["milk_volume_liters"] > 0

    def test_purity_high(self, model):
        result = model.compute({"feed_kg": 10.0, "digestion_efficiency": 0.65,
                                "blood_absorption_rate": 0.80, "mammary_filtration": 0.90})
        assert result["purity_index"] > 0.9

    def test_more_feed_more_milk(self, model):
        r1 = model.compute({"feed_kg": 5.0})
        r2 = model.compute({"feed_kg": 15.0})
        assert r2["milk_volume_liters"] > r1["milk_volume_liters"]

    def test_zero_feed(self, model):
        result = model.compute({"feed_kg": 0.0})
        assert result["milk_volume_liters"] == 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "النحل" in model.islamic_source
