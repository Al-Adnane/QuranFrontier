#!/usr/bin/env python3
"""Tests for AlZalzalahSeismicWave (QSM-399)."""
import pytest
from science.al_zalzalah_seismic_wave.al_zalzalah_seismic_wave import AlZalzalahSeismicWave


class TestAlZalzalahSeismicWave:

    @pytest.fixture
    def model(self):
        return AlZalzalahSeismicWave()

    def test_initialization(self, model):
        assert model.model_id == "QSM-399"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("PGA" in s or "seismic" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"magnitude": 6.0, "distance_km": 50.0, "depth_km": 10.0})
        for key in ("pga", "intensity_mm", "energy_joules", "zalzalah_score"):
            assert key in result

    def test_pga_positive(self, model):
        result = model.compute({"magnitude": 5.0, "distance_km": 30.0})
        assert result["pga"] > 0

    def test_pga_attenuates_with_distance(self, model):
        r_close = model.compute({"magnitude": 6.0, "distance_km": 10.0})
        r_far = model.compute({"magnitude": 6.0, "distance_km": 200.0})
        assert r_far["pga"] < r_close["pga"]

    def test_larger_magnitude_higher_pga(self, model):
        r_low = model.compute({"magnitude": 4.0, "distance_km": 50.0})
        r_high = model.compute({"magnitude": 8.0, "distance_km": 50.0})
        assert r_high["pga"] > r_low["pga"]

    def test_energy_formula(self, model):
        result = model.compute({"magnitude": 6.0})
        expected = 10 ** (1.5 * 6.0 + 4.8)
        assert abs(result["energy_joules"] - expected) / expected < 0.001

    def test_intensity_mm_integer(self, model):
        result = model.compute({"magnitude": 7.0, "distance_km": 20.0})
        assert isinstance(result["intensity_mm"], int)
        assert 1 <= result["intensity_mm"] <= 12

    def test_zalzalah_score_range(self, model):
        result = model.compute({"magnitude": 7.5})
        assert 0.0 <= result["zalzalah_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-399"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "99" in model.islamic_source
