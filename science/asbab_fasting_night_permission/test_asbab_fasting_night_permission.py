#!/usr/bin/env python3
"""Tests for AsbabFastingNightPermission (QSM-741)."""
import pytest
from science.asbab_fasting_night_permission.asbab_fasting_night_permission import (
    AsbabFastingNightPermission,
)


class TestAsbabFastingNightPermission:

    @pytest.fixture
    def model(self):
        return AsbabFastingNightPermission()

    def test_initialization(self, model):
        assert model.model_id == "QSM-741"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "البقرة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_required_keys(self, model):
        result = model.compute({"time_of_day": 12.0, "fasting_day": True})
        for key in ("permitted", "time_window", "p_permission", "constraint_type"):
            assert key in result

    def test_daytime_fasting_forbidden(self, model):
        result = model.compute({"time_of_day": 12.0, "fasting_day": True})
        assert result["permitted"] is False
        assert result["p_permission"] == 0.0

    def test_nighttime_fasting_permitted(self, model):
        result = model.compute({"time_of_day": 22.0, "fasting_day": True})
        assert result["permitted"] is True
        assert result["p_permission"] == 1.0

    def test_early_morning_permitted(self, model):
        result = model.compute({"time_of_day": 3.0, "fasting_day": True})
        assert result["permitted"] is True

    def test_non_fasting_always_permitted(self, model):
        result = model.compute({"time_of_day": 12.0, "fasting_day": False})
        assert result["permitted"] is True
        assert result["p_permission"] == 1.0

    def test_time_window_is_tuple(self, model):
        result = model.compute({"time_of_day": 12.0, "fasting_day": True})
        assert isinstance(result["time_window"], tuple)
        assert len(result["time_window"]) == 2

    def test_time_window_values(self, model):
        result = model.compute({"time_of_day": 12.0, "fasting_day": True})
        sunset, fajr = result["time_window"]
        assert sunset == 18.0
        assert fajr == 4.5

    def test_constraint_type_temporal_when_fasting(self, model):
        result = model.compute({"time_of_day": 10.0, "fasting_day": True})
        assert result["constraint_type"] == "temporal_fasting"

    def test_constraint_type_none_when_not_fasting(self, model):
        result = model.compute({"time_of_day": 10.0, "fasting_day": False})
        assert result["constraint_type"] == "none"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
