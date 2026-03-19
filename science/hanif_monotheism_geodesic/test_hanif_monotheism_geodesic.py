#!/usr/bin/env python3
"""Tests for HanifMonotheismGeodesic (QSM-548)."""
import math
import pytest
from science.hanif_monotheism_geodesic.hanif_monotheism_geodesic import HanifMonotheismGeodesic


class TestHanifMonotheismGeodesic:

    @pytest.fixture
    def model(self):
        return HanifMonotheismGeodesic()

    def test_initialization(self, model):
        assert model.model_id == "QSM-548"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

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
        for key in ("geodesic_length", "central_angle", "is_hanif_path", "curvature"):
            assert key in result

    def test_same_point_zero_distance(self, model):
        result = model.compute({"theta1": 1.0, "phi1": 0.5, "theta2": 1.0, "phi2": 0.5})
        assert abs(result["geodesic_length"]) < 1e-9

    def test_antipodal_maximum_angle(self, model):
        result = model.compute({"theta1": 0.0, "phi1": 0.0, "theta2": math.pi, "phi2": 0.0})
        assert abs(result["central_angle"] - math.pi) < 1e-6

    def test_curvature_positive(self, model):
        result = model.compute({"radius": 2.0})
        assert result["curvature"] > 0

    def test_curvature_formula(self, model):
        result = model.compute({"radius": 2.0})
        assert abs(result["curvature"] - 0.25) < 1e-9

    def test_geodesic_length_positive(self, model):
        result = model.compute({"theta1": 0.5, "phi1": 0.0, "theta2": 1.5, "phi2": 1.0})
        assert result["geodesic_length"] >= 0

    def test_hanif_path_flag(self, model):
        # Close points => short path => hanif (direct)
        result = model.compute({"theta1": 0.5, "phi1": 0.0, "theta2": 0.6, "phi2": 0.1})
        assert result["is_hanif_path"] is True

    def test_non_hanif_long_path(self, model):
        # Nearly antipodal => angle > pi/2 => not hanif
        result = model.compute({"theta1": 0.0, "phi1": 0.0, "theta2": math.pi * 0.9, "phi2": 0.0})
        assert result["is_hanif_path"] is False

    def test_radius_scales_length(self, model):
        r1 = model.compute({"theta1": 0.5, "phi1": 0.0, "theta2": 1.5, "phi2": 1.0, "radius": 1.0})
        r2 = model.compute({"theta1": 0.5, "phi1": 0.0, "theta2": 1.5, "phi2": 1.0, "radius": 2.0})
        assert abs(r2["geodesic_length"] / r1["geodesic_length"] - 2.0) < 1e-9

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["geodesic_length"] >= 0

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-548"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
