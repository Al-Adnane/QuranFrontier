#!/usr/bin/env python3
"""Tests for the QiblaDirectionalAlignment module (QSM-083)."""
import pytest
import math
from science.qibla_directional_alignment.qibla_directional_alignment import QiblaDirectionalAlignment


class TestQiblaDirectionalAlignment:

    @pytest.fixture
    def model(self):
        return QiblaDirectionalAlignment()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-083"
        assert model.islamic_source is not None
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert isinstance(structs, list)
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert isinstance(eqs, list)
        assert len(eqs) > 0

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"latitude": 51.5, "longitude": -0.1})
        assert "qibla_angle" in result
        assert "great_circle_distance_km" in result
        assert "alignment_precision" in result

    def test_distance_from_mecca_is_zero(self, model):
        result = model.compute({"latitude": 21.4225, "longitude": 39.8262})
        assert result["great_circle_distance_km"] < 1e-4

    def test_london_qibla_direction(self, model):
        """From London, Qibla should be roughly SE."""
        result = model.compute({"latitude": 51.5074, "longitude": -0.1278})
        assert 90.0 <= result["qibla_angle"] <= 135.0

    def test_new_york_qibla_direction(self, model):
        """From New York, Qibla should be roughly NE."""
        result = model.compute({"latitude": 40.7128, "longitude": -74.0060})
        assert 30.0 <= result["qibla_angle"] <= 80.0

    def test_bearing_range(self, model):
        """Bearing should always be in [0, 360)."""
        for lat, lon in [(-33.9, 18.4), (35.7, 139.7), (55.8, 37.6), (-23.5, -46.6)]:
            result = model.compute({"latitude": lat, "longitude": lon})
            assert 0.0 <= result["qibla_angle"] < 360.0

    def test_alignment_precision_range(self, model):
        for lat, lon in [(0.0, 0.0), (51.5, -0.1), (40.7, -74.0), (21.4, 39.8)]:
            result = model.compute({"latitude": lat, "longitude": lon})
            assert 0.0 < result["alignment_precision"] <= 1.0

    def test_alignment_precision_max_at_mecca(self, model):
        mecca = model.compute({"latitude": 21.4225, "longitude": 39.8262})
        london = model.compute({"latitude": 51.5074, "longitude": -0.1278})
        assert mecca["alignment_precision"] > london["alignment_precision"]

    def test_london_distance_range(self, model):
        result = model.compute({"latitude": 51.5074, "longitude": -0.1278})
        assert 4000.0 <= result["great_circle_distance_km"] <= 5500.0

    def test_haversine_symmetry(self, model):
        """Distance from A to B equals distance from B to A."""
        lat1, lon1 = math.radians(51.5), math.radians(-0.1)
        lat2, lon2 = model.mecca_lat, model.mecca_lon
        d1 = model._haversine_distance_km(lat1, lon1, lat2, lon2)
        d2 = model._haversine_distance_km(lat2, lon2, lat1, lon1)
        assert abs(d1 - d2) < 1e-6

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result

    def test_empty_input_defaults(self, model):
        """Empty input defaults to lat=0, lon=0."""
        result = model.compute({})
        assert isinstance(result, dict)
        assert result["great_circle_distance_km"] > 0

    def test_custom_mecca_config(self):
        """Custom Mecca coordinates should be respected."""
        custom = QiblaDirectionalAlignment(config={"mecca_lat_deg": 0.0, "mecca_lon_deg": 0.0})
        result = custom.compute({"latitude": 0.0, "longitude": 0.0})
        assert result["great_circle_distance_km"] < 1e-4
