#!/usr/bin/env python3
"""Tests for FalaqDawnPhotonicTransition (QSM-534)."""
import math
import pytest
from science.falaq_dawn_photonic_transition.falaq_dawn_photonic_transition import (
    FalaqDawnPhotonicTransition,
)


class TestFalaqDawnPhotonicTransition:

    @pytest.fixture
    def model(self):
        return FalaqDawnPhotonicTransition()

    def test_initialization(self, model):
        assert model.model_id == "QSM-534"
        assert model.name is not None
        assert model.framework is not None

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
        result = model.compute({"I0": 1000.0, "sigma": 0.01, "n_density": 80.0})
        for key in ("transmitted_intensity", "optical_depth", "percolation_threshold", "dawn_occurred"):
            assert key in result

    def test_zero_density_zero_transmission(self, model):
        result = model.compute({"n_density": 0.0, "sigma": 0.01, "path_length": 1.0, "I0": 1000.0})
        assert result["transmitted_intensity"] < 1e-9

    def test_high_density_approaches_I0(self, model):
        result = model.compute({"n_density": 1000.0, "sigma": 0.1, "path_length": 1.0, "I0": 1000.0})
        assert result["transmitted_intensity"] > 990.0

    def test_dawn_detected_above_threshold(self, model):
        result = model.compute({"n_density": 200.0, "sigma": 0.01, "path_length": 1.0})
        assert result["dawn_occurred"] is True

    def test_no_dawn_below_threshold(self, model):
        result = model.compute({"n_density": 0.5, "sigma": 0.01, "path_length": 1.0})
        assert result["dawn_occurred"] is False

    def test_optical_depth_formula(self, model):
        result = model.compute({"n_density": 50.0, "sigma": 0.02, "path_length": 2.0})
        expected_tau = 0.02 * 50.0 * 2.0
        assert abs(result["optical_depth"] - expected_tau) < 1e-9

    def test_transition_fraction_range(self, model):
        result = model.compute({"n_density": 80.0, "sigma": 0.01})
        assert 0.0 <= result["transition_fraction"] <= 1.0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["transmitted_intensity"] >= 0

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-534"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
