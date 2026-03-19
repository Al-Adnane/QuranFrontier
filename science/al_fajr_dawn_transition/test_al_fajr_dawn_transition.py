#!/usr/bin/env python3
"""Tests for AlFajrDawnTransition (QSM-389)."""
import pytest
from science.al_fajr_dawn_transition.al_fajr_dawn_transition import AlFajrDawnTransition


class TestAlFajrDawnTransition:

    @pytest.fixture
    def model(self):
        return AlFajrDawnTransition()

    def test_initialization(self, model):
        assert model.model_id == "QSM-389"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("sigmoid" in s.lower() or "logistic" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"t_values": [1.0, 2.0, 3.0], "t_dawn": 2.0})
        for key in ("intensities", "transition_rate", "t_50pct", "fajr_score"):
            assert key in result

    def test_inflection_at_t_dawn(self, model):
        result = model.compute({"t_values": [6.0], "t_dawn": 6.0, "sharpness": 1.0})
        assert abs(result["intensities"][0] - 0.5) < 0.001

    def test_monotone_increasing(self, model):
        result = model.compute({"t_values": [0.0, 5.0, 10.0], "t_dawn": 5.0, "sharpness": 2.0})
        assert result["intensities"][0] < result["intensities"][1] < result["intensities"][2]

    def test_intensity_bounds(self, model):
        result = model.compute({"t_values": [-100.0, 100.0], "t_dawn": 0.0})
        assert result["intensities"][0] < 0.01
        assert result["intensities"][1] > 0.99

    def test_t_50pct_equals_t_dawn(self, model):
        result = model.compute({"t_values": [6.0], "t_dawn": 6.0})
        assert result["t_50pct"] == 6.0

    def test_higher_sharpness_faster_transition(self, model):
        r_slow = model.compute({"t_values": [5.0], "t_dawn": 6.0, "sharpness": 0.5})
        r_fast = model.compute({"t_values": [5.0], "t_dawn": 6.0, "sharpness": 5.0})
        # Steeper k → lower value before dawn (faster transition)
        assert r_slow["intensities"][0] > r_fast["intensities"][0]

    def test_fajr_score_nonnegative(self, model):
        result = model.compute({"t_values": [6.0], "t_dawn": 6.0, "sharpness": 1.0})
        assert result["fajr_score"] >= 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-389"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "89" in model.islamic_source
