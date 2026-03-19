#!/usr/bin/env python3
"""Tests for AlJathiyahKneelingMechanics (QSM-345)."""
import math
import pytest
from science.al_jathiyah_kneeling_mechanics.al_jathiyah_kneeling_mechanics import AlJathiyahKneelingMechanics


class TestAlJathiyahKneelingMechanics:

    @pytest.fixture
    def model(self):
        return AlJathiyahKneelingMechanics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-345"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"body_mass": 70.0, "height": 1.75, "kneeling_angle": 45.0})
        for key in ("torque", "balance_point", "stability", "jathiyah_score"):
            assert key in result

    def test_torque_zero_at_upright(self, model):
        result = model.compute({"body_mass": 70.0, "height": 1.75, "kneeling_angle": 0.0})
        assert abs(result["torque"]) < 1e-9

    def test_torque_positive_at_90(self, model):
        result = model.compute({"body_mass": 70.0, "height": 1.75, "kneeling_angle": 90.0})
        assert result["torque"] > 0

    def test_stability_in_range(self, model):
        result = model.compute({"body_mass": 70.0, "height": 1.75, "kneeling_angle": 60.0})
        assert 0.0 <= result["stability"] <= 1.0

    def test_heavier_body_higher_torque(self, model):
        r1 = model.compute({"body_mass": 50.0, "height": 1.75, "kneeling_angle": 45.0})
        r2 = model.compute({"body_mass": 100.0, "height": 1.75, "kneeling_angle": 45.0})
        assert r2["torque"] > r1["torque"]

    def test_jathiyah_score_non_negative(self, model):
        result = model.compute({"body_mass": 70.0, "height": 1.75, "kneeling_angle": 90.0})
        assert result["jathiyah_score"] >= 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-345"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_balance_point_at_upright(self, model):
        result = model.compute({"body_mass": 70.0, "height": 1.75, "kneeling_angle": 0.0})
        assert abs(result["balance_point"] - 1.75 / 2) < 1e-9
