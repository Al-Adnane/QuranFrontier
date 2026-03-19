#!/usr/bin/env python3
"""Tests for AlTurMountainBoundary (QSM-352)."""
import pytest
from science.al_tur_mountain_boundary.al_tur_mountain_boundary import AlTurMountainBoundary


class TestAlTurMountainBoundary:

    @pytest.fixture
    def model(self):
        return AlTurMountainBoundary()

    def test_initialization(self, model):
        assert model.model_id == "QSM-352"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"mountain_height": 1000.0, "wind_speed": 10.0, "n_x": 20})
        for key in ("wave_amplitude", "wavelength", "standing_wave_ratio", "tur_score"):
            assert key in result

    def test_wave_amplitude_positive(self, model):
        result = model.compute({"mountain_height": 2000.0, "wind_speed": 15.0, "n_x": 20})
        assert result["wave_amplitude"] > 0

    def test_wavelength_positive(self, model):
        result = model.compute({"mountain_height": 1000.0, "wind_speed": 10.0, "n_x": 20})
        assert result["wavelength"] > 0

    def test_standing_wave_ratio_in_range(self, model):
        result = model.compute({"mountain_height": 500.0, "wind_speed": 5.0, "n_x": 10})
        assert 0.0 <= result["standing_wave_ratio"] <= 1.0

    def test_tur_score_range(self, model):
        result = model.compute({"mountain_height": 3000.0, "wind_speed": 20.0, "n_x": 30})
        assert 0.0 <= result["tur_score"] <= 1.0

    def test_higher_wind_longer_wavelength(self, model):
        r1 = model.compute({"mountain_height": 1000.0, "wind_speed": 5.0, "n_x": 10})
        r2 = model.compute({"mountain_height": 1000.0, "wind_speed": 20.0, "n_x": 10})
        assert r2["wavelength"] > r1["wavelength"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-352"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_taller_mountain_larger_amplitude(self, model):
        r1 = model.compute({"mountain_height": 500.0, "wind_speed": 10.0, "n_x": 10})
        r2 = model.compute({"mountain_height": 5000.0, "wind_speed": 10.0, "n_x": 10})
        assert r2["wave_amplitude"] > r1["wave_amplitude"]
