#!/usr/bin/env python3
"""Tests for AlDukhanSmokeDiffusion (QSM-344)."""
import pytest
from science.al_dukhan_smoke_diffusion.al_dukhan_smoke_diffusion import AlDukhanSmokeDiffusion


class TestAlDukhanSmokeDiffusion:

    @pytest.fixture
    def model(self):
        return AlDukhanSmokeDiffusion()

    def test_initialization(self, model):
        assert model.model_id == "QSM-344"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"emission_rate": 1.0, "wind_speed": 3.0,
                                "x_values": [100.0, 500.0], "stability_class": "D"})
        for key in ("concentrations", "max_concentration", "spread_sigma", "dukhan_score"):
            assert key in result

    def test_concentrations_positive(self, model):
        result = model.compute({"emission_rate": 1.0, "wind_speed": 3.0,
                                "x_values": [100.0, 500.0, 1000.0], "stability_class": "C"})
        assert all(c > 0 for c in result["concentrations"])

    def test_concentration_decreases_with_x(self, model):
        result = model.compute({"emission_rate": 1.0, "wind_speed": 5.0,
                                "x_values": [100.0, 1000.0, 5000.0], "stability_class": "D"})
        concs = result["concentrations"]
        assert concs[0] > concs[2]

    def test_dukhan_score_range(self, model):
        result = model.compute({"emission_rate": 1.0, "wind_speed": 3.0,
                                "x_values": [200.0, 500.0], "stability_class": "B"})
        assert 0.0 <= result["dukhan_score"] <= 1.0

    def test_higher_emission_higher_concentration(self, model):
        r1 = model.compute({"emission_rate": 1.0, "wind_speed": 5.0,
                            "x_values": [500.0], "stability_class": "D"})
        r2 = model.compute({"emission_rate": 10.0, "wind_speed": 5.0,
                            "x_values": [500.0], "stability_class": "D"})
        assert r2["max_concentration"] > r1["max_concentration"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-344"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_unknown_stability_defaults(self, model):
        result = model.compute({"emission_rate": 1.0, "wind_speed": 3.0,
                                "x_values": [500.0], "stability_class": "Z"})
        assert result["max_concentration"] > 0

    def test_spread_sigma_positive(self, model):
        result = model.compute({"emission_rate": 2.0, "wind_speed": 4.0,
                                "x_values": [300.0, 600.0], "stability_class": "A"})
        assert result["spread_sigma"] > 0
