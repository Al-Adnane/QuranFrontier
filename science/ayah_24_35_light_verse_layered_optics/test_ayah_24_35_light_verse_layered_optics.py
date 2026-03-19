#!/usr/bin/env python3
"""Tests for Ayah2435LightVerseLayeredOptics (QSM-807)."""
import pytest
from science.ayah_24_35_light_verse_layered_optics.ayah_24_35_light_verse_layered_optics import Ayah2435LightVerseLayeredOptics


class TestAyah2435LightVerseLayeredOptics:

    @pytest.fixture
    def model(self):
        return Ayah2435LightVerseLayeredOptics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-807"

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("total_output_lumens", "amplification_factor", "spectral_purity", "optical_layers"):
            assert key in result

    def test_amplification_above_one(self, model):
        r = model.compute({})
        assert r["amplification_factor"] > 1.0

    def test_four_layers(self, model):
        assert model.compute({})["optical_layers"] == 4

    def test_spectral_purity_bounded(self, model):
        r = model.compute({})
        assert 0.0 <= r["spectral_purity"] <= 1.0

    def test_output_increases_with_reflectivity(self, model):
        r1 = model.compute({"niche_reflectivity": 0.5})
        r2 = model.compute({"niche_reflectivity": 0.9})
        assert r2["total_output_lumens"] > r1["total_output_lumens"]

    def test_output_scales_with_lamp(self, model):
        r1 = model.compute({"lamp_luminosity": 50.0})
        r2 = model.compute({"lamp_luminosity": 100.0})
        assert abs(r2["total_output_lumens"] / r1["total_output_lumens"] - 2.0) < 0.01

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "كَمِشْكَاةٍ" in model.islamic_source
