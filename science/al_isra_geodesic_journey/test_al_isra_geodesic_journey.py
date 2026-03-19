#!/usr/bin/env python3
"""Tests for AlIsraGeodesicJourney (QSM-317)."""
import math
import pytest
from science.al_isra_geodesic_journey.al_isra_geodesic_journey import AlIsraGeodesicJourney


class TestAlIsraGeodesicJourney:

    @pytest.fixture
    def model(self):
        return AlIsraGeodesicJourney()

    def test_initialization(self, model):
        assert model.model_id == "QSM-317"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Haversine" in s or "great circle" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("Haversine" in e or "arcsin" in e.lower() or "sin" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("distance_km", "bearing", "midpoint", "isra_score"):
            assert key in result

    def test_mecca_to_jerusalem_distance(self, model):
        result = model.compute({
            "lat1": 21.4225, "lon1": 39.8262,
            "lat2": 31.7767, "lon2": 35.2345,
        })
        assert 1000.0 < result["distance_km"] < 2000.0

    def test_zero_distance_same_point(self, model):
        result = model.compute({
            "lat1": 0.0, "lon1": 0.0,
            "lat2": 0.0, "lon2": 0.0,
        })
        assert abs(result["distance_km"]) < 1e-6

    def test_bearing_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["bearing"] < 360.0

    def test_midpoint_valid_coords(self, model):
        result = model.compute({})
        lat, lon = result["midpoint"]
        assert -90.0 <= lat <= 90.0
        assert -180.0 <= lon <= 180.0

    def test_isra_score_range(self, model):
        result = model.compute({})
        assert 0.0 < result["isra_score"] <= 1.0

    def test_longer_distance_lower_score(self, model):
        r_short = model.compute({"lat1": 0, "lon1": 0, "lat2": 1, "lon2": 0})
        r_long = model.compute({"lat1": 0, "lon1": 0, "lat2": 45, "lon2": 0})
        assert r_short["isra_score"] > r_long["isra_score"]

    def test_symmetry_of_distance(self, model):
        r1 = model.compute({"lat1": 21.4, "lon1": 39.8, "lat2": 31.8, "lon2": 35.2})
        r2 = model.compute({"lat1": 31.8, "lon1": 35.2, "lat2": 21.4, "lon2": 39.8})
        assert abs(r1["distance_km"] - r2["distance_km"]) < 1e-6

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-317"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_known_distance_equator(self, model):
        # 1 degree of longitude at equator ≈ 111.32 km
        result = model.compute({"lat1": 0, "lon1": 0, "lat2": 0, "lon2": 1})
        assert abs(result["distance_km"] - 111.32) < 0.5
