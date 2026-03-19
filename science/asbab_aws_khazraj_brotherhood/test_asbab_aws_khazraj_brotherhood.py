#!/usr/bin/env python3
"""Tests for AsbabAwsKhazrajBrotherhood (QSM-743)."""
import pytest
from science.asbab_aws_khazraj_brotherhood.asbab_aws_khazraj_brotherhood import (
    AsbabAwsKhazrajBrotherhood,
)


class TestAsbabAwsKhazrajBrotherhood:

    @pytest.fixture
    def model(self):
        return AsbabAwsKhazrajBrotherhood()

    def test_initialization(self, model):
        assert model.model_id == "QSM-743"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "عمران" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"tribe_a_size": 100, "tribe_b_size": 100,
                                "conflict_level": 0.5, "divine_intervention": True})
        for key in ("union_size", "conflict_reduction", "brotherhood_index", "polarization"):
            assert key in result

    def test_union_size(self, model):
        result = model.compute({"tribe_a_size": 200, "tribe_b_size": 300,
                                "conflict_level": 0.5, "divine_intervention": True})
        assert result["union_size"] == 500

    def test_divine_intervention_reduces_conflict(self, model):
        r_yes = model.compute({"tribe_a_size": 100, "tribe_b_size": 100,
                               "conflict_level": 0.8, "divine_intervention": True})
        r_no = model.compute({"tribe_a_size": 100, "tribe_b_size": 100,
                              "conflict_level": 0.8, "divine_intervention": False})
        # With divine intervention, brotherhood = 1-conflict = 0.2 (true brotherhood)
        # Without, brotherhood_index reflects remaining conflict level = 0.8
        # The divine case achieves ACTUAL brotherhood while no-divine reflects conflict
        assert r_yes["conflict_reduction"] > r_no["conflict_reduction"]

    def test_brotherhood_index_range(self, model):
        result = model.compute({"conflict_level": 0.5, "divine_intervention": True})
        assert 0.0 <= result["brotherhood_index"] <= 1.0

    def test_polarization_formula(self, model):
        result = model.compute({"conflict_level": 0.8, "divine_intervention": True})
        assert abs(result["polarization"] - 0.64) < 1e-9

    def test_no_intervention_conflict_reduction_zero(self, model):
        result = model.compute({"conflict_level": 0.8, "divine_intervention": False})
        assert result["conflict_reduction"] == 0.0

    def test_divine_conflict_reduction_equals_conflict(self, model):
        result = model.compute({"conflict_level": 0.6, "divine_intervention": True})
        assert abs(result["conflict_reduction"] - 0.6) < 1e-9

    def test_verify(self, model):
        assert model.verify()["valid"] is True
