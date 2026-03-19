#!/usr/bin/env python3
"""Tests for NahlBeeNavigation (QSM-632)."""
import pytest
from science.nahl_bee_navigation.nahl_bee_navigation import NahlBeeNavigation


class TestNahlBeeNavigation:

    @pytest.fixture
    def model(self):
        return NahlBeeNavigation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-632"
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
        result = model.compute({"distance_m": 500.0})
        for key in ("waggle_ms", "decoded_distance_m", "dance_angle_deg"):
            assert key in result

    def test_encode_decode_roundtrip(self, model):
        d = 600.0
        tw = model.waggle_duration_ms(d)
        d2 = model.decode_distance(tw)
        assert abs(d2 - d) < 0.01

    def test_longer_distance_longer_waggle(self, model):
        tw1 = model.waggle_duration_ms(100.0)
        tw2 = model.waggle_duration_ms(1000.0)
        assert tw2 > tw1

    def test_dance_angle_normalised(self, model):
        angle = model.dance_angle_deg(10.0, 300.0)
        assert -180.0 <= angle <= 180.0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
