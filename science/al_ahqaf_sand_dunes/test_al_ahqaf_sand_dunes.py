#!/usr/bin/env python3
"""Tests for AlAhqafSandDunes (QSM-346)."""
import pytest
from science.al_ahqaf_sand_dunes.al_ahqaf_sand_dunes import AlAhqafSandDunes


class TestAlAhqafSandDunes:

    @pytest.fixture
    def model(self):
        return AlAhqafSandDunes()

    def test_initialization(self, model):
        assert model.model_id == "QSM-346"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"wind_speed": 8.0, "sand_density": 1600.0,
                                "slope_angle": 25.0, "n_steps": 50})
        for key in ("transport_rate", "dune_height", "avalanche_risk", "ahqaf_score"):
            assert key in result

    def test_transport_non_negative(self, model):
        result = model.compute({"wind_speed": 8.0, "sand_density": 1600.0,
                                "slope_angle": 20.0, "n_steps": 50})
        assert result["transport_rate"] >= 0.0

    def test_below_threshold_zero_transport(self, model):
        result = model.compute({"wind_speed": 3.0, "sand_density": 1600.0,
                                "slope_angle": 10.0, "n_steps": 10})
        assert result["transport_rate"] == 0.0

    def test_avalanche_steep_slope(self, model):
        result = model.compute({"wind_speed": 8.0, "sand_density": 1600.0,
                                "slope_angle": 40.0, "n_steps": 10})
        assert result["avalanche_risk"] is True

    def test_no_avalanche_gentle_slope(self, model):
        result = model.compute({"wind_speed": 8.0, "sand_density": 1600.0,
                                "slope_angle": 20.0, "n_steps": 10})
        assert result["avalanche_risk"] is False

    def test_higher_wind_higher_transport(self, model):
        r1 = model.compute({"wind_speed": 6.0, "sand_density": 1600.0, "slope_angle": 20.0, "n_steps": 10})
        r2 = model.compute({"wind_speed": 12.0, "sand_density": 1600.0, "slope_angle": 20.0, "n_steps": 10})
        assert r2["transport_rate"] > r1["transport_rate"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-346"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_ahqaf_score_range(self, model):
        result = model.compute({"wind_speed": 10.0, "sand_density": 1600.0,
                                "slope_angle": 30.0, "n_steps": 100})
        assert 0.0 <= result["ahqaf_score"] <= 1.0
