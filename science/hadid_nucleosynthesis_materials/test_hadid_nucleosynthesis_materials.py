#!/usr/bin/env python3
"""Tests for HadidNucleosynthesisMaterials (QSM-674)."""
import pytest
from science.hadid_nucleosynthesis_materials.hadid_nucleosynthesis_materials import HadidNucleosynthesisMaterials


class TestHadidNucleosynthesisMaterials:

    @pytest.fixture
    def model(self):
        return HadidNucleosynthesisMaterials()

    def test_initialization(self, model):
        assert model.model_id == "QSM-674"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("yield_strength_MPa", "binding_energy_MeV", "apf_bcc"):
            assert key in result

    def test_hall_petch_strengthening(self, model):
        r_large = model.compute({"grain_size_um": 1000})
        r_small = model.compute({"grain_size_um": 10})
        assert r_small["yield_strength_MPa"] > r_large["yield_strength_MPa"]

    def test_binding_energy(self, model):
        result = model.compute({})
        assert abs(result["binding_energy_MeV"] - 8.7906) < 0.01

    def test_bcc_apf(self, model):
        result = model.compute({})
        assert abs(result["apf_bcc"] - 0.6802) < 0.001

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
