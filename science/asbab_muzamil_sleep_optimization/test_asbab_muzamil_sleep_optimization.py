#!/usr/bin/env python3
"""Tests for AsbabMuzamilSleepOptimization (QSM-755)."""
import pytest
from science.asbab_muzamil_sleep_optimization.asbab_muzamil_sleep_optimization import (
    AsbabMuzamilSleepOptimization,
)


class TestAsbabMuzamilSleepOptimization:

    @pytest.fixture
    def model(self):
        return AsbabMuzamilSleepOptimization()

    def test_initialization(self, model):
        assert model.model_id == "QSM-755"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "المزمل" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"sleep_hours": 7.0, "prayer_hours": 2.0})
        for key in ("sleep_debt", "prayer_quality", "optimal_split", "sustainable"):
            assert key in result

    def test_full_sleep_no_debt(self, model):
        result = model.compute({"sleep_hours": 8.0, "prayer_hours": 2.0})
        assert result["sleep_debt"] == 0.0

    def test_low_sleep_creates_debt(self, model):
        result = model.compute({"sleep_hours": 4.0})
        assert result["sleep_debt"] == 4.0

    def test_debt_reduces_prayer_quality(self, model):
        r_good = model.compute({"sleep_hours": 8.0, "prayer_hours": 2.0})
        r_bad = model.compute({"sleep_hours": 4.0, "prayer_hours": 2.0})
        assert r_good["prayer_quality"] > r_bad["prayer_quality"]

    def test_sustainable_with_adequate_sleep(self, model):
        result = model.compute({"sleep_hours": 7.0})
        assert result["sustainable"] is True

    def test_not_sustainable_with_high_debt(self, model):
        result = model.compute({"sleep_hours": 3.0})
        assert result["sustainable"] is False

    def test_optimal_split_is_dict(self, model):
        result = model.compute({})
        assert isinstance(result["optimal_split"], dict)
        assert "sleep" in result["optimal_split"]
        assert "prayer" in result["optimal_split"]

    def test_prayer_quality_non_negative(self, model):
        result = model.compute({"sleep_hours": 0.0, "prayer_hours": 3.0})
        assert result["prayer_quality"] >= 0.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True
