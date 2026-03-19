#!/usr/bin/env python3
"""Tests for RaDThunderAcoustics (QSM-629)."""
import pytest
from science.ra_d_thunder_acoustics.ra_d_thunder_acoustics import RaDThunderAcoustics


class TestRaDThunderAcoustics:

    @pytest.fixture
    def model(self):
        return RaDThunderAcoustics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-629"
        assert model.name is not None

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
        result = model.compute({"observer_dist_m": 500.0})
        for key in ("pressure_Pa", "spl_dB", "time_delay_s"):
            assert key in result

    def test_pressure_decreases_with_distance(self, model):
        P1 = model.pressure_at_distance(1000.0, 1.0, 100.0)
        P2 = model.pressure_at_distance(1000.0, 1.0, 1000.0)
        assert P2 < P1

    def test_time_delay_positive(self, model):
        t = model.time_delay(500.0)
        assert t > 0

    def test_distance_from_delay_round_trip(self, model):
        d_orig = 1500.0
        t = model.time_delay(d_orig)
        d_calc = model.distance_from_delay(t)
        assert abs(d_calc - d_orig) < 0.01

    def test_spl_increases_with_pressure(self, model):
        spl1 = model.spl_dB(1.0)
        spl2 = model.spl_dB(100.0)
        assert spl2 > spl1

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
