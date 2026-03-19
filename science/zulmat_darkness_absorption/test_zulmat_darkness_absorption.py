#!/usr/bin/env python3
"""Tests for ZulmatDarknessAbsorption (QSM-545)."""
import math
import pytest
from science.zulmat_darkness_absorption.zulmat_darkness_absorption import ZulmatDarknessAbsorption


class TestZulmatDarknessAbsorption:

    @pytest.fixture
    def model(self):
        return ZulmatDarknessAbsorption()

    def test_initialization(self, model):
        assert model.model_id == "QSM-545"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures_count(self, model):
        assert len(model.get_mathematical_structures()) >= 3

    def test_key_equations_count(self, model):
        assert len(model.get_key_equations()) >= 2

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("transmitted_intensity", "optical_depth", "albedo", "opacity", "is_zulmat"):
            assert key in result

    def test_zero_alpha_full_transmission(self, model):
        result = model.compute({"alpha": 0.0, "x": 5.0, "I0": 10.0})
        assert abs(result["albedo"] - 1.0) < 1e-9

    def test_high_alpha_is_zulmat(self, model):
        result = model.compute({"alpha": 50.0, "x": 1.0})
        assert result["is_zulmat"] is True

    def test_beer_lambert_formula(self, model):
        result = model.compute({"I0": 10.0, "alpha": 2.0, "x": 3.0})
        expected = 10.0 * math.exp(-6.0)
        assert abs(result["transmitted_intensity"] - expected) < 1e-9

    def test_half_depth(self, model):
        result = model.compute({"alpha": math.log(2), "x": 1.0, "I0": 1.0})
        assert abs(result["albedo"] - 0.5) < 1e-6

    def test_opacity_plus_albedo_one(self, model):
        result = model.compute({"alpha": 1.0, "x": 2.0})
        assert abs(result["albedo"] + result["opacity"] - 1.0) < 1e-9

    def test_optical_depth_formula(self, model):
        result = model.compute({"alpha": 3.0, "x": 4.0})
        assert abs(result["optical_depth"] - 12.0) < 1e-9

    def test_low_alpha_not_zulmat(self, model):
        result = model.compute({"alpha": 0.001, "x": 1.0})
        assert result["is_zulmat"] is False

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["transmitted_intensity"] >= 0

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-545"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
