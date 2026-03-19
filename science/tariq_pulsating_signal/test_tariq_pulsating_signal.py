#!/usr/bin/env python3
"""Tests for TariqPulsatingSignal (QSM-616)."""
import pytest
from science.tariq_pulsating_signal.tariq_pulsating_signal import TariqPulsatingSignal


class TestTariqPulsatingSignal:

    @pytest.fixture
    def model(self):
        return TariqPulsatingSignal()

    def test_initialization(self, model):
        assert model.model_id == "QSM-616"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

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
        for key in ("fundamental_freq", "harmonics", "pulse_count", "period", "spectral_power"):
            assert key in result

    def test_fundamental_freq_inverse_period(self, model):
        result = model.compute({"period": 0.1})
        assert abs(result["fundamental_freq"] - 10.0) < 1e-9

    def test_pulse_count(self, model):
        result = model.compute({"period": 0.1, "t_obs": 1.0})
        assert result["pulse_count"] == 10

    def test_harmonics_count(self, model):
        result = model.compute({"n_harmonics": 7})
        assert len(result["harmonics"]) == 7

    def test_harmonics_ascending(self, model):
        result = model.compute({})
        h = result["harmonics"]
        assert all(h[i] < h[i+1] for i in range(len(h)-1))

    def test_spectral_power_positive(self, model):
        result = model.compute({})
        assert result["spectral_power"] > 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
