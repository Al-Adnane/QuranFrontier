#!/usr/bin/env python3
"""Tests for IsrafilTrumpetWave (QSM-648)."""
import pytest
from science.israfil_trumpet_wave.israfil_trumpet_wave import IsrafilTrumpetWave


class TestIsrafilTrumpetWave:

    @pytest.fixture
    def model(self):
        return IsrafilTrumpetWave()

    def test_initialization(self, model):
        assert model.model_id == "QSM-648"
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
        for key in ("resonance_freq_Hz", "energy_J", "wavelength_m"):
            assert key in result

    def test_second_harmonic_doubles(self, model):
        f1 = model.resonance_frequency(1.0, 1)
        f2 = model.resonance_frequency(1.0, 2)
        assert abs(f2 / f1 - 2.0) < 1e-6

    def test_energy_positive(self, model):
        assert model.energy_quantum(1, 1e9) > 0

    def test_wavelength_c_over_f(self, model):
        f = 1e9
        lam = model.wavelength(f)
        assert abs(lam * f - model.C_LIGHT) < 1.0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
