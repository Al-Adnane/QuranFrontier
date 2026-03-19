#!/usr/bin/env python3
"""Tests for AlLaylDarkEnergy (QSM-392)."""
import pytest
from science.al_layl_dark_energy.al_layl_dark_energy import AlLaylDarkEnergy


class TestAlLaylDarkEnergy:

    @pytest.fixture
    def model(self):
        return AlLaylDarkEnergy()

    def test_initialization(self, model):
        assert model.model_id == "QSM-392"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("dark energy" in s.lower() or "Hubble" in s or "Ω" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"Omega_Lambda": 0.7, "Omega_matter": 0.3, "H0": 70.0})
        for key in ("expansion_rates", "dark_energy_fraction", "acceleration", "layl_score"):
            assert key in result

    def test_h0_at_z0(self, model):
        result = model.compute({"Omega_Lambda": 0.7, "Omega_matter": 0.3,
                                "H0": 70.0, "z_values": [0.0]})
        assert abs(result["expansion_rates"][0] - 70.0) < 0.01

    def test_expansion_increases_with_z(self, model):
        result = model.compute({"Omega_Lambda": 0.3, "Omega_matter": 0.7,
                                "H0": 70.0, "z_values": [0.0, 2.0]})
        assert result["expansion_rates"][1] > result["expansion_rates"][0]

    def test_dark_energy_fraction_range(self, model):
        result = model.compute({"Omega_Lambda": 0.7, "Omega_matter": 0.3})
        assert 0.0 <= result["dark_energy_fraction"] <= 1.0

    def test_acceleration_positive_for_lambda_dominated(self, model):
        result = model.compute({"Omega_Lambda": 0.9, "Omega_matter": 0.1})
        assert result["acceleration"] > 0

    def test_layl_score_range(self, model):
        result = model.compute({"Omega_Lambda": 0.7})
        assert 0.0 <= result["layl_score"] <= 1.0

    def test_expansion_rates_length(self, model):
        result = model.compute({"z_values": [0, 1, 2, 3, 4]})
        assert len(result["expansion_rates"]) == 5

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-392"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "92" in model.islamic_source
