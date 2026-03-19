#!/usr/bin/env python3
"""Tests for AsbabZaynabSocialNormOverride (QSM-750)."""
import pytest
from science.asbab_zaynab_social_norm_override.asbab_zaynab_social_norm_override import (
    AsbabZaynabSocialNormOverride,
)


class TestAsbabZaynabSocialNormOverride:

    @pytest.fixture
    def model(self):
        return AsbabZaynabSocialNormOverride()

    def test_initialization(self, model):
        assert model.model_id == "QSM-750"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الأحزاب" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"old_norm_strength": 0.8, "divine_override": True})
        for key in ("new_norm_strength", "norm_delta", "adoption_ban", "equilibrium_type"):
            assert key in result

    def test_divine_override_max_norm(self, model):
        result = model.compute({"old_norm_strength": 0.8, "divine_override": True})
        assert result["new_norm_strength"] == 1.0

    def test_divine_override_adoption_ban(self, model):
        result = model.compute({"divine_override": True})
        assert result["adoption_ban"] is True

    def test_divine_equilibrium_type(self, model):
        result = model.compute({"divine_override": True})
        assert result["equilibrium_type"] == "divinely_established"

    def test_no_divine_no_ban(self, model):
        result = model.compute({"divine_override": False})
        assert result["adoption_ban"] is False

    def test_no_divine_social_convention(self, model):
        result = model.compute({"divine_override": False})
        assert result["equilibrium_type"] == "social_convention"

    def test_norm_delta_calculation(self, model):
        result = model.compute({"old_norm_strength": 0.8, "divine_override": True})
        assert abs(result["norm_delta"] - 0.2) < 1e-9

    def test_norm_strength_range(self, model):
        result = model.compute({"old_norm_strength": 0.5, "divine_override": False,
                                "social_resistance": 0.3})
        assert 0.0 <= result["new_norm_strength"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True
