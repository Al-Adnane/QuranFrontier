#!/usr/bin/env python3
"""Tests for AlDuhaCircadianRhythm (QSM-393)."""
import pytest
from science.al_duha_circadian_rhythm.al_duha_circadian_rhythm import AlDuhaCircadianRhythm


class TestAlDuhaCircadianRhythm:

    @pytest.fixture
    def model(self):
        return AlDuhaCircadianRhythm()

    def test_initialization(self, model):
        assert model.model_id == "QSM-393"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("circadian" in s.lower() or "cosine" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"period": 24.0, "amplitude": 1.0, "phase": 0.0, "n_cycles": 1})
        for key in ("cycle_values", "peak_times", "trough_times", "duha_score"):
            assert key in result

    def test_max_equals_amplitude(self, model):
        result = model.compute({"amplitude": 2.0, "period": 24.0, "phase": 0.0})
        assert abs(max(result["cycle_values"]) - 2.0) < 0.01

    def test_min_equals_neg_amplitude(self, model):
        result = model.compute({"amplitude": 1.5, "period": 24.0, "phase": 0.0})
        assert abs(min(result["cycle_values"]) + 1.5) < 0.01

    def test_peak_times_list(self, model):
        result = model.compute({"period": 24.0, "n_cycles": 2})
        assert isinstance(result["peak_times"], list)
        assert len(result["peak_times"]) > 0

    def test_duha_score_range(self, model):
        result = model.compute({"amplitude": 1.0})
        assert 0.0 <= result["duha_score"] < 1.0

    def test_higher_amplitude_higher_score(self, model):
        r_low = model.compute({"amplitude": 0.5})
        r_high = model.compute({"amplitude": 10.0})
        assert r_high["duha_score"] > r_low["duha_score"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-393"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "93" in model.islamic_source
