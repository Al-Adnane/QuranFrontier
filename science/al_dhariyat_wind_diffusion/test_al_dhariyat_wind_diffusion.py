#!/usr/bin/env python3
"""Tests for AlDhariyatWindDiffusion (QSM-351)."""
import math
import pytest
from science.al_dhariyat_wind_diffusion.al_dhariyat_wind_diffusion import AlDhariyatWindDiffusion


class TestAlDhariyatWindDiffusion:

    @pytest.fixture
    def model(self):
        return AlDhariyatWindDiffusion()

    def test_initialization(self, model):
        assert model.model_id == "QSM-351"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"n_particles": 50, "diffusivity": 1.0, "n_steps": 50, "seed": 0})
        for key in ("mean_displacement", "rms_displacement", "diffusion_coeff_measured", "dhariyat_score"):
            assert key in result

    def test_rms_positive(self, model):
        result = model.compute({"n_particles": 100, "diffusivity": 1.0, "n_steps": 100, "seed": 42})
        assert result["rms_displacement"] > 0

    def test_diffusion_coeff_positive(self, model):
        result = model.compute({"n_particles": 100, "diffusivity": 1.0, "n_steps": 100, "seed": 0})
        assert result["diffusion_coeff_measured"] > 0

    def test_zero_diffusivity_zero_rms(self, model):
        result = model.compute({"n_particles": 10, "diffusivity": 0.0, "n_steps": 50, "seed": 0})
        assert result["rms_displacement"] == 0.0

    def test_higher_diffusivity_higher_rms(self, model):
        r1 = model.compute({"n_particles": 200, "diffusivity": 0.5, "n_steps": 100, "seed": 42})
        r2 = model.compute({"n_particles": 200, "diffusivity": 5.0, "n_steps": 100, "seed": 42})
        assert r2["rms_displacement"] > r1["rms_displacement"]

    def test_dhariyat_score_range(self, model):
        result = model.compute({"n_particles": 100, "diffusivity": 1.0, "n_steps": 100, "seed": 7})
        assert result["dhariyat_score"] >= 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-351"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mean_near_zero_large_ensemble(self, model):
        result = model.compute({"n_particles": 1000, "diffusivity": 1.0, "n_steps": 100, "seed": 123})
        assert abs(result["mean_displacement"]) < 5.0
