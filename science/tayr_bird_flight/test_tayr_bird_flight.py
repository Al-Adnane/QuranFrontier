#!/usr/bin/env python3
"""Tests for TayrBirdFlight (QSM-640)."""
import pytest
from science.tayr_bird_flight.tayr_bird_flight import TayrBirdFlight


class TestTayrBirdFlight:

    @pytest.fixture
    def model(self):
        return TayrBirdFlight()

    def test_initialization(self, model):
        assert model.model_id == "QSM-640"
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
        result = model.compute({})
        for key in ("lift_N", "drag_N", "glide_ratio", "power_W"):
            assert key in result

    def test_lift_scales_v_squared(self, model):
        L1 = model.lift(10.0, 0.05, 1.0)
        L2 = model.lift(20.0, 0.05, 1.0)
        assert abs(L2 / L1 - 4.0) < 0.001

    def test_glide_ratio_correct(self, model):
        LD = model.glide_ratio(1.2, 0.06)
        assert abs(LD - 20.0) < 0.001

    def test_level_flight_speed_positive(self, model):
        v = model.level_flight_speed(5.0, 0.05, 1.0)
        assert v > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
