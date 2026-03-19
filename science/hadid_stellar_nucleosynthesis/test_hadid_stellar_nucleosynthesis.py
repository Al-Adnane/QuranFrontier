#!/usr/bin/env python3
"""Tests for HadidStellarNucleosynthesis (QSM-233)."""
import math
import pytest
from science.hadid_stellar_nucleosynthesis.hadid_stellar_nucleosynthesis import HadidStellarNucleosynthesis


class TestHadidStellarNucleosynthesis:

    @pytest.fixture
    def model(self):
        return HadidStellarNucleosynthesis()

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-233"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "57" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("SEMF" in s or "binding" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 4

    # compute() contract
    def test_compute_default_fe56(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"Z": 26, "A": 56})
        for key in ("binding_energy_MeV", "binding_per_nucleon",
                    "stability_index", "is_iron_peak", "hadid_score"):
            assert key in result, f"Missing key: {key}"

    def test_fe56_is_iron_peak(self, model):
        result = model.compute({"Z": 26, "A": 56})
        assert result["is_iron_peak"] is True

    def test_fe56_binding_per_nucleon_range(self, model):
        result = model.compute({"Z": 26, "A": 56})
        # Fe-56 SEMF value should be near 8.79 MeV/nucleon
        assert 7.0 < result["binding_per_nucleon"] < 10.0

    def test_heavy_nucleus_not_iron_peak(self, model):
        result = model.compute({"Z": 79, "A": 197})
        assert result["is_iron_peak"] is False

    def test_hadid_score_range(self, model):
        result = model.compute({"Z": 26, "A": 56})
        assert 0.0 <= result["hadid_score"] < 1.0

    def test_stability_index_fe56_near_unity(self, model):
        result = model.compute({"Z": 26, "A": 56})
        # Fe-56 is the reference; stability index should be ~1.0
        assert 0.85 < result["stability_index"] < 1.15

    def test_nickel_in_iron_peak(self, model):
        result = model.compute({"Z": 28, "A": 58})  # Ni-58
        assert result["is_iron_peak"] is True

    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 5
