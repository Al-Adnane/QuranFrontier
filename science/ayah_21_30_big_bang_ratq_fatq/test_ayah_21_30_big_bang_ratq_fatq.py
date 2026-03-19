#!/usr/bin/env python3
"""Tests for Ayah2130BigBangRatqFatq (QSM-800)."""
import math
import pytest
from science.ayah_21_30_big_bang_ratq_fatq.ayah_21_30_big_bang_ratq_fatq import Ayah2130BigBangRatqFatq


class TestAyah2130BigBangRatqFatq:

    @pytest.fixture
    def model(self):
        return Ayah2130BigBangRatqFatq()

    def test_initialization(self, model):
        assert model.model_id == "QSM-800"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"t_seconds": 1e10})
        for key in ("scale_factor", "density", "temperature_K", "ratq_state", "fatq_age_seconds"):
            assert key in result

    def test_ratq_at_zero(self, model):
        result = model.compute({"t_seconds": 0.0})
        assert result["ratq_state"] is True
        assert result["scale_factor"] == 0.0

    def test_fatq_after_expansion(self, model):
        result = model.compute({"t_seconds": 1e10})
        assert result["ratq_state"] is False
        assert result["scale_factor"] > 0

    def test_scale_factor_increases(self, model):
        r1 = model.compute({"t_seconds": 1e10})
        r2 = model.compute({"t_seconds": 1e15})
        assert r2["scale_factor"] > r1["scale_factor"]

    def test_temperature_decreases(self, model):
        r1 = model.compute({"t_seconds": 1e10})
        r2 = model.compute({"t_seconds": 1e15})
        assert r2["temperature_K"] < r1["temperature_K"]

    def test_density_positive(self, model):
        result = model.compute({"t_seconds": 1e10})
        assert result["density"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "رَتْقًا" in model.islamic_source
