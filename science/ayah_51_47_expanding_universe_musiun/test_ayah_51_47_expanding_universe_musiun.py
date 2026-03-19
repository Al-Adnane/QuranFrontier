#!/usr/bin/env python3
"""Tests for Ayah5147ExpandingUniverseMusiun (QSM-801)."""
import pytest
from science.ayah_51_47_expanding_universe_musiun.ayah_51_47_expanding_universe_musiun import Ayah5147ExpandingUniverseMusiun


class TestAyah5147ExpandingUniverseMusiun:

    @pytest.fixture
    def model(self):
        return Ayah5147ExpandingUniverseMusiun()

    def test_initialization(self, model):
        assert model.model_id == "QSM-801"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"distance_Mpc": 100.0, "H0": 67.4})
        for key in ("recession_velocity_km_s", "redshift", "lookback_time_Gyr", "is_expanding"):
            assert key in result

    def test_hubble_law_linear(self, model):
        r1 = model.compute({"distance_Mpc": 100.0, "H0": 70.0})
        r2 = model.compute({"distance_Mpc": 200.0, "H0": 70.0})
        assert abs(r2["recession_velocity_km_s"] - 2 * r1["recession_velocity_km_s"]) < 1.0

    def test_redshift_positive(self, model):
        result = model.compute({"distance_Mpc": 50.0})
        assert result["redshift"] > 0

    def test_is_expanding_always_true(self, model):
        result = model.compute({"distance_Mpc": 1.0})
        assert result["is_expanding"] is True

    def test_lookback_time_positive(self, model):
        result = model.compute({"distance_Mpc": 100.0})
        assert result["lookback_time_Gyr"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "لَمُوسِعُونَ" in model.islamic_source
