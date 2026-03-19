#!/usr/bin/env python3
"""Tests for PrimordialDukhanPlasma (QSM-515)."""
import math
import pytest
from science.primordial_dukhan_plasma.primordial_dukhan_plasma import PrimordialDukhanPlasma


REC_INPUTS = {"H0": 70.0, "Omega_m": 0.3, "Omega_lambda": 0.7, "z": 1100.0}


class TestPrimordialDukhanPlasma:

    @pytest.fixture
    def model(self):
        return PrimordialDukhanPlasma()

    # Initialisation
    def test_model_id(self, model):
        assert model.model_id == "QSM-515"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_name_framework(self, model):
        assert model.name is not None
        assert model.framework is not None

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    # Descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("H(z)" in s or "Hubble" in s or "Friedmann" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 4
        assert any("H(z)" in e or "H0" in e for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute(REC_INPUTS)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute(REC_INPUTS)
        for key in ("redshift", "temperature_K", "hubble_rate_km_s_mpc",
                    "hubble_time_gyr", "viscosity_pa_s", "sound_speed_km_s",
                    "sound_horizon_mpc", "phase_transition", "recombination_z_est"):
            assert key in result, f"Missing key: {key}"

    def test_temperature_at_recombination(self, model):
        result = model.compute(REC_INPUTS)
        # T(z=1100) = 2.725 * 1101 ≈ 2999.725 K
        expected = 2.725 * 1101.0
        assert abs(result["temperature_K"] - expected) / expected < 0.01

    def test_phase_transition_true_at_z1100(self, model):
        result = model.compute(REC_INPUTS)
        assert result["phase_transition"] is True

    def test_phase_transition_false_at_low_z(self, model):
        # At z=1, T = 2.725*2 = 5.45 K << 3000 K, so no phase transition
        result = model.compute({"H0": 70.0, "Omega_m": 0.3,
                                "Omega_lambda": 0.7, "z": 1.0})
        assert result["phase_transition"] is False

    def test_hubble_rate_positive(self, model):
        result = model.compute(REC_INPUTS)
        assert result["hubble_rate_km_s_mpc"] > 0

    def test_hubble_increases_with_z(self, model):
        r_low = model.compute({"z": 10.0})
        r_high = model.compute({"z": 1100.0})
        assert r_high["hubble_rate_km_s_mpc"] > r_low["hubble_rate_km_s_mpc"]

    def test_temperature_increases_with_z(self, model):
        r_low = model.compute({"z": 100.0})
        r_high = model.compute({"z": 1100.0})
        assert r_high["temperature_K"] > r_low["temperature_K"]

    def test_viscosity_positive(self, model):
        result = model.compute(REC_INPUTS)
        assert result["viscosity_pa_s"] > 0

    def test_viscosity_increases_with_z(self, model):
        r_low = model.compute({"z": 100.0})
        r_high = model.compute({"z": 1100.0})
        assert r_high["viscosity_pa_s"] > r_low["viscosity_pa_s"]

    def test_sound_speed_positive(self, model):
        result = model.compute(REC_INPUTS)
        assert result["sound_speed_km_s"] > 0

    def test_sound_speed_bounded(self, model):
        result = model.compute(REC_INPUTS)
        # Must be < c (speed of light ≈ 2.998e5 km/s)
        assert result["sound_speed_km_s"] < 3e5

    def test_sound_horizon_physical(self, model):
        result = model.compute(REC_INPUTS)
        # Simplified model gives comoving r_s in range [10, 1500] Mpc
        assert 10.0 < result["sound_horizon_mpc"] < 1500.0

    def test_recombination_z_estimate(self, model):
        result = model.compute(REC_INPUTS)
        # 3000/2.725 - 1 ≈ 1100.9
        assert abs(result["recombination_z_est"] - 1100.9) < 5.0

    def test_hubble_time_positive(self, model):
        result = model.compute(REC_INPUTS)
        assert result["hubble_time_gyr"] > 0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["redshift"] == 1100.0

    # verify()
    def test_verify_valid(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-515"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 5
