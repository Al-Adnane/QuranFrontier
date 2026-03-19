#!/usr/bin/env python3
"""Tests for AdhanAcousticPropagation (QSM-206)."""
import math
import pytest
from science.adhan_acoustic_propagation.adhan_acoustic_propagation import AdhanAcousticPropagation


class TestAdhanAcousticPropagation:

    @pytest.fixture
    def model(self):
        return AdhanAcousticPropagation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-206"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("intensity" in s.lower() or "wave" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({})
        for key in ("intensities", "coverage_radius", "wavelength", "adhan_score"):
            assert key in result

    def test_intensities_decrease_with_distance(self, model):
        result = model.compute({"distances": [10.0, 100.0, 500.0, 1000.0]})
        intens = result["intensities"]
        assert all(intens[i] > intens[i + 1] for i in range(len(intens) - 1))

    def test_adhan_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["adhan_score"] < 1.0

    def test_wavelength_formula(self, model):
        result = model.compute({"frequency": 343.0})
        assert abs(result["wavelength"] - 1.0) < 1e-9

    def test_higher_power_more_coverage(self, model):
        r1 = model.compute({"source_power": 10.0})
        r2 = model.compute({"source_power": 10000.0})
        assert r2["coverage_radius"] > r1["coverage_radius"]

    def test_intensities_length_matches_distances(self, model):
        distances = [50.0, 200.0, 800.0]
        result = model.compute({"distances": distances})
        assert len(result["intensities"]) == len(distances)

    def test_all_intensities_positive(self, model):
        result = model.compute({"distances": [1.0, 10.0, 100.0]})
        assert all(i > 0 for i in result["intensities"])

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
