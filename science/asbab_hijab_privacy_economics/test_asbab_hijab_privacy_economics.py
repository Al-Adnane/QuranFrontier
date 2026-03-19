#!/usr/bin/env python3
"""Tests for AsbabHijabPrivacyEconomics (QSM-751)."""
import pytest
from science.asbab_hijab_privacy_economics.asbab_hijab_privacy_economics import (
    AsbabHijabPrivacyEconomics,
)


class TestAsbabHijabPrivacyEconomics:

    @pytest.fixture
    def model(self):
        return AsbabHijabPrivacyEconomics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-751"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "الأحزاب" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"visitors": 5, "intrusion_level": 0.7, "screen_type": "hijab"})
        for key in ("privacy_score", "cost_intrusion", "benefit_access", "net_utility"):
            assert key in result

    def test_hijab_privacy_score(self, model):
        result = model.compute({"screen_type": "hijab"})
        assert result["privacy_score"] == 0.95

    def test_door_privacy_score(self, model):
        result = model.compute({"screen_type": "door"})
        assert result["privacy_score"] == 0.70

    def test_hijab_higher_privacy_than_door(self, model):
        r_h = model.compute({"screen_type": "hijab"})
        r_d = model.compute({"screen_type": "door"})
        assert r_h["privacy_score"] > r_d["privacy_score"]

    def test_hijab_lower_cost_than_door(self, model):
        r_h = model.compute({"intrusion_level": 0.8, "screen_type": "hijab"})
        r_d = model.compute({"intrusion_level": 0.8, "screen_type": "door"})
        assert r_h["cost_intrusion"] < r_d["cost_intrusion"]

    def test_benefit_access_range(self, model):
        result = model.compute({"visitors": 10})
        assert 0.0 < result["benefit_access"] < 1.0

    def test_net_utility_is_float(self, model):
        result = model.compute({"visitors": 5, "intrusion_level": 0.5})
        assert isinstance(result["net_utility"], float)

    def test_invalid_screen_defaults_hijab(self, model):
        result = model.compute({"screen_type": "unknown"})
        assert result["privacy_score"] == 0.95

    def test_verify(self, model):
        assert model.verify()["valid"] is True
