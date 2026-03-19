#!/usr/bin/env python3
"""Tests for AsbabTablighUrgency567 (QSM-748)."""
import math
import pytest
from science.asbab_tabligh_urgency_5_67.asbab_tabligh_urgency_5_67 import (
    AsbabTablighUrgency567,
)


class TestAsbabTablighUrgency567:

    @pytest.fixture
    def model(self):
        return AsbabTablighUrgency567()

    def test_initialization(self, model):
        assert model.model_id == "QSM-748"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "المائدة" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"delay_days": 0.0, "message_criticality": 1.0})
        for key in ("urgency_score", "information_loss", "reach_decay", "imperative_strength"):
            assert key in result

    def test_no_delay_max_urgency(self, model):
        result = model.compute({"delay_days": 0.0, "message_criticality": 1.0})
        assert abs(result["urgency_score"] - 1.0) < 1e-9

    def test_delay_reduces_urgency(self, model):
        r1 = model.compute({"delay_days": 0.0, "message_criticality": 1.0})
        r2 = model.compute({"delay_days": 30.0, "message_criticality": 1.0})
        assert r2["urgency_score"] < r1["urgency_score"]

    def test_urgency_plus_loss_equals_one(self, model):
        result = model.compute({"delay_days": 15.0, "message_criticality": 0.8})
        assert abs(result["urgency_score"] + result["information_loss"] - 1.0) < 1e-9

    def test_immediate_absolute_imperative(self, model):
        result = model.compute({"delay_days": 0.0, "message_criticality": 1.0})
        assert result["imperative_strength"] == "absolute"

    def test_reach_decay_at_zero(self, model):
        result = model.compute({"delay_days": 0.0})
        assert abs(result["reach_decay"] - 1.0) < 1e-9

    def test_reach_decay_halves_at_tau(self, model):
        result = model.compute({"delay_days": 30.0})
        assert abs(result["reach_decay"] - math.exp(-1)) < 1e-9

    def test_imperative_strength_high(self, model):
        result = model.compute({"delay_days": 5.0, "message_criticality": 0.7})
        assert result["imperative_strength"] in ("absolute", "high", "moderate")

    def test_verify(self, model):
        assert model.verify()["valid"] is True
