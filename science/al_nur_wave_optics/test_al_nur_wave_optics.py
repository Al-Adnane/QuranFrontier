#!/usr/bin/env python3
"""Tests for AlNurWaveOptics (QSM-324)."""
import pytest
from science.al_nur_wave_optics.al_nur_wave_optics import AlNurWaveOptics


class TestAlNurWaveOptics:

    @pytest.fixture
    def model(self):
        return AlNurWaveOptics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-324"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("λ" in e or "lambda" in e.lower() or "cos" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("intensity_pattern", "fringe_spacing", "max_intensity", "nur_score"):
            assert key in result

    def test_pattern_length(self, model):
        result = model.compute({"n_points": 50})
        assert len(result["intensity_pattern"]) == 50

    def test_fringe_spacing_formula(self, model):
        lam, d, L = 500e-9, 1e-4, 1.0
        result = model.compute({"wavelength": lam, "slit_separation": d, "screen_distance": L, "n_points": 10})
        expected = lam * L / d
        assert abs(result["fringe_spacing"] - expected) < 1e-15

    def test_max_intensity_positive(self, model):
        result = model.compute({})
        assert result["max_intensity"] > 0

    def test_intensity_non_negative(self, model):
        result = model.compute({"n_points": 100})
        assert all(v >= 0.0 for v in result["intensity_pattern"])

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_shorter_wavelength_smaller_fringe(self, model):
        r1 = model.compute({"wavelength": 400e-9, "slit_separation": 1e-4, "screen_distance": 1.0, "n_points": 10})
        r2 = model.compute({"wavelength": 700e-9, "slit_separation": 1e-4, "screen_distance": 1.0, "n_points": 10})
        assert r1["fringe_spacing"] < r2["fringe_spacing"]
