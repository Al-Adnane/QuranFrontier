#!/usr/bin/env python3
"""Tests for HadidIronMetallurgy (QSM-622)."""
import pytest
from science.hadid_iron_metallurgy.hadid_iron_metallurgy import HadidIronMetallurgy


class TestHadidIronMetallurgy:

    @pytest.fixture
    def model(self):
        return HadidIronMetallurgy()

    def test_initialization(self, model):
        assert model.model_id == "QSM-622"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("lattice_param_angstrom", "packing_fraction",
                    "binding_energy_MeV", "youngs_modulus_GPa"):
            assert key in result

    def test_lattice_param_angstrom(self, model):
        result = model.compute({})
        assert abs(result["lattice_param_angstrom"] - 2.87) < 0.01

    def test_binding_energy_peak(self, model):
        result = model.compute({})
        assert result["binding_energy_MeV"] > 8.7

    def test_packing_fraction_bcc(self, model):
        result = model.compute({})
        assert abs(result["packing_fraction"] - 0.6802) < 0.001

    def test_youngs_modulus_gpa(self, model):
        result = model.compute({})
        assert abs(result["youngs_modulus_GPa"] - 200.0) < 1.0

    def test_elastic_strain_reasonable(self, model):
        result = model.compute({"stress_pa": 200e6})
        assert 0.0 < result["elastic_strain"] < 0.01

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
