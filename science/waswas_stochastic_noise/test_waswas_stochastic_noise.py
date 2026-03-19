#!/usr/bin/env python3
"""Tests for WaswasStochasticNoise (QSM-615)."""
import pytest
from science.waswas_stochastic_noise.waswas_stochastic_noise import WaswasStochasticNoise


class TestWaswasStochasticNoise:

    @pytest.fixture
    def model(self):
        return WaswasStochasticNoise()

    def test_initialization(self, model):
        assert model.model_id == "QSM-615"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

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
        for key in ("P_signal", "P_noise", "SNR", "SNR_dB", "sigma_effective", "decision_quality"):
            assert key in result

    def test_more_noise_lower_snr(self, model):
        r_low = model.compute({"signal": [1.0]*5, "sigma_waswas": 0.1})
        r_high = model.compute({"signal": [1.0]*5, "sigma_waswas": 2.0})
        assert r_low["SNR"] > r_high["SNR"]

    def test_iman_increases_snr(self, model):
        r_no_iman = model.compute({"signal": [1.0]*5, "sigma_waswas": 1.0, "iman_level": 0.0})
        r_iman = model.compute({"signal": [1.0]*5, "sigma_waswas": 1.0, "iman_level": 2.0})
        assert r_iman["SNR"] > r_no_iman["SNR"]

    def test_decision_quality_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["decision_quality"] <= 1.0

    def test_p_signal_nonneg(self, model):
        result = model.compute({})
        assert result["P_signal"] >= 0.0

    def test_sigma_effective_reduced_by_iman(self, model):
        r1 = model.compute({"sigma_waswas": 1.0, "iman_level": 0.0})
        r2 = model.compute({"sigma_waswas": 1.0, "iman_level": 1.0})
        assert r2["sigma_effective"] < r1["sigma_effective"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
