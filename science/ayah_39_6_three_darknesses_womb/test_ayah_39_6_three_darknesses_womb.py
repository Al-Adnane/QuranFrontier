#!/usr/bin/env python3
"""Tests for Ayah396ThreeDarknessesWomb (QSM-823)."""
import pytest
from science.ayah_39_6_three_darknesses_womb.ayah_39_6_three_darknesses_womb import Ayah396ThreeDarknessesWomb


class TestAyah396ThreeDarknessesWomb:

    @pytest.fixture
    def model(self):
        return Ayah396ThreeDarknessesWomb()

    def test_initialization(self, model):
        assert model.model_id == "QSM-823"

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"incident_light_W_m2": 1000.0})
        for key in ("transmitted_light", "total_attenuation_dB", "darkness_layers", "fetal_light_percent"):
            assert key in result

    def test_three_layers(self, model):
        result = model.compute({})
        assert result["darkness_layers"] == 3

    def test_light_attenuated(self, model):
        result = model.compute({"incident_light_W_m2": 1000.0})
        assert result["transmitted_light"] < 1000.0

    def test_fetal_light_low(self, model):
        result = model.compute({"incident_light_W_m2": 1000.0,
                                "layer_thicknesses_cm": [2.0, 1.0, 0.5],
                                "absorption_coefficients": [1.5, 2.0, 1.0]})
        assert result["fetal_light_percent"] < 1.0

    def test_thicker_layers_less_light(self, model):
        r1 = model.compute({"layer_thicknesses_cm": [1.0, 0.5, 0.3]})
        r2 = model.compute({"layer_thicknesses_cm": [3.0, 2.0, 1.0]})
        assert r2["transmitted_light"] < r1["transmitted_light"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "الزمر" in model.islamic_source
