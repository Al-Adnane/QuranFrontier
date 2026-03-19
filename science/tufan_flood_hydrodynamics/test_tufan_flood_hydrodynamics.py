#!/usr/bin/env python3
"""Tests for TufanFloodHydrodynamics (QSM-690)."""
import math
import pytest
from science.tufan_flood_hydrodynamics.tufan_flood_hydrodynamics import TufanFloodHydrodynamics


class TestTufanFloodHydrodynamics:

    @pytest.fixture
    def model(self):
        return TufanFloodHydrodynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-690"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("front_velocity_ms", "wave_height_m", "inundation_dist_m"):
            assert key in result

    def test_deeper_faster_front(self, model):
        r1 = model.compute({"initial_depth_m": 5.0})
        r2 = model.compute({"initial_depth_m": 20.0})
        assert r2["front_velocity_ms"] > r1["front_velocity_ms"]

    def test_front_velocity_relation(self, model):
        result = model.compute({"initial_depth_m": 10.0})
        c0 = math.sqrt(9.81 * 10.0)
        assert abs(result["front_velocity_ms"] - 2.0 * c0) < 1e-9

    def test_inundation_grows_with_time(self, model):
        r1 = model.compute({"initial_depth_m": 10.0, "time_s": 30.0})
        r2 = model.compute({"initial_depth_m": 10.0, "time_s": 120.0})
        assert r2["inundation_dist_m"] > r1["inundation_dist_m"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
