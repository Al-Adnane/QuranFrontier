#!/usr/bin/env python3
"""Tests for AlRadThunderWave (QSM-313)."""
import math
import pytest
from science.al_rad_thunder_wave.al_rad_thunder_wave import AlRadThunderWave


class TestAlRadThunderWave:

    @pytest.fixture
    def model(self):
        return AlRadThunderWave()

    def test_initialization(self, model):
        assert model.model_id == "QSM-313"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("wave" in s.lower() or "u(x" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"amplitude": 1.0, "frequency": 100.0})
        for key in ("wave_profile", "wavelength", "period", "energy", "rad_score"):
            assert key in result

    def test_wavelength_correct(self, model):
        result = model.compute({"frequency": 343.0})
        assert abs(result["wavelength"] - 1.0) < 1e-9

    def test_period_correct(self, model):
        result = model.compute({"frequency": 100.0})
        assert abs(result["period"] - 0.01) < 1e-12

    def test_wave_profile_length(self, model):
        xs = [0.0, 1.0, 2.0, 3.0, 4.0]
        result = model.compute({"x_values": xs})
        assert len(result["wave_profile"]) == 5

    def test_energy_nonneg(self, model):
        result = model.compute({})
        assert result["energy"] >= 0.0

    def test_higher_amplitude_more_energy(self, model):
        r1 = model.compute({"amplitude": 1.0})
        r2 = model.compute({"amplitude": 10.0})
        assert r2["energy"] > r1["energy"]

    def test_rad_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["rad_score"] <= 1.0

    def test_zero_at_x_zero_t_zero(self, model):
        result = model.compute({"amplitude": 1.0, "frequency": 100.0, "x_values": [0.0], "t": 0.0})
        assert abs(result["wave_profile"][0]) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-313"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"
