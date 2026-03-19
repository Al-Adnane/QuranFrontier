#!/usr/bin/env python3
"""Tests for AlTariqPulseSignal (QSM-386)."""
import pytest
from science.al_tariq_pulse_signal.al_tariq_pulse_signal import AlTariqPulseSignal


class TestAlTariqPulseSignal:

    @pytest.fixture
    def model(self):
        return AlTariqPulseSignal()

    def test_initialization(self, model):
        assert model.model_id == "QSM-386"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("pulse" in s.lower() or "SNR" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("SNR" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"period": 1.0, "amplitude": 1.0, "n_pulses": 5})
        for key in ("pulse_times", "snr", "period_detected", "tariq_score"):
            assert key in result

    def test_snr_positive(self, model):
        result = model.compute({"amplitude": 2.0, "noise": 0.1})
        assert result["snr"] > 0

    def test_tariq_score_range(self, model):
        result = model.compute({"amplitude": 1.0, "noise": 0.5})
        assert 0.0 <= result["tariq_score"] <= 1.0

    def test_pulse_times_count(self, model):
        result = model.compute({"n_pulses": 7, "period": 2.0})
        assert len(result["pulse_times"]) == 7

    def test_higher_amplitude_higher_snr(self, model):
        r_low = model.compute({"amplitude": 1.0, "noise": 0.1})
        r_high = model.compute({"amplitude": 5.0, "noise": 0.1})
        assert r_high["snr"] > r_low["snr"]

    def test_period_detected_accuracy(self, model):
        result = model.compute({"period": 3.0, "n_pulses": 10})
        assert abs(result["period_detected"] - 3.0) < 0.01

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-386"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "86" in model.islamic_source
