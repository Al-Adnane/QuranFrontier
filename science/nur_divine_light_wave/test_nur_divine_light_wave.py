#!/usr/bin/env python3
"""Tests for NurDivineLightWave (QSM-546)."""
import math
import pytest
from science.nur_divine_light_wave.nur_divine_light_wave import NurDivineLightWave


class TestNurDivineLightWave:

    @pytest.fixture
    def model(self):
        return NurDivineLightWave()

    def test_initialization(self, model):
        assert model.model_id == "QSM-546"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures_count(self, model):
        assert len(model.get_mathematical_structures()) >= 3

    def test_key_equations_count(self, model):
        assert len(model.get_key_equations()) >= 2

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("phase_velocity", "refractive_index", "wavenumber", "energy_density"):
            assert key in result

    def test_vacuum_n_equals_one(self, model):
        result = model.compute({"epsilon_r": 1.0, "mu_r": 1.0})
        assert abs(result["refractive_index"] - 1.0) < 1e-9

    def test_phase_velocity_formula(self, model):
        result = model.compute({"epsilon_r": 1.0, "mu_r": 1.0, "c": 3e8})
        assert abs(result["phase_velocity"] - 3e8) < 1.0

    def test_dense_medium_slower(self, model):
        r1 = model.compute({"epsilon_r": 1.0, "mu_r": 1.0, "c": 3e8})
        r2 = model.compute({"epsilon_r": 4.0, "mu_r": 1.0, "c": 3e8})
        assert r2["phase_velocity"] < r1["phase_velocity"]

    def test_refractive_index_formula(self, model):
        result = model.compute({"epsilon_r": 4.0, "mu_r": 1.0})
        assert abs(result["refractive_index"] - 2.0) < 1e-9

    def test_energy_density_positive(self, model):
        result = model.compute({"E0": 2.0, "epsilon_r": 1.0})
        assert result["energy_density"] > 0

    def test_energy_density_quadratic(self, model):
        r1 = model.compute({"E0": 1.0, "epsilon_r": 1.0})
        r2 = model.compute({"E0": 2.0, "epsilon_r": 1.0})
        assert abs(r2["energy_density"] / r1["energy_density"] - 4.0) < 1e-9

    def test_wavelength_positive(self, model):
        result = model.compute({"frequency": 2.0, "c": 1.0})
        assert result["wavelength"] > 0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["phase_velocity"] > 0

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-546"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
