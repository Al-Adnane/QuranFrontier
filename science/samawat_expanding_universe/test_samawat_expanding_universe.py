#!/usr/bin/env python3
"""Tests for SamawatExpandingUniverse (QSM-231)."""
import math
import pytest
from science.samawat_expanding_universe.samawat_expanding_universe import SamawatExpandingUniverse


class TestSamawatExpandingUniverse:

    @pytest.fixture
    def model(self):
        return SamawatExpandingUniverse()

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-231"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "51:47" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("Friedmann" in s or "H²" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 4
        assert any("H²" in eq or "H0" in eq for eq in eqs)

    # compute() contract
    def test_compute_default_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("hubble_rate", "scale_factor", "age_universe_gyr",
                    "expansion_rate", "samawat_score"):
            assert key in result, f"Missing key: {key}"

    def test_scale_factor_at_z_zero(self, model):
        result = model.compute({"z_redshift": 0.0})
        assert abs(result["scale_factor"] - 1.0) < 1e-10

    def test_scale_factor_decreases_with_z(self, model):
        r1 = model.compute({"z_redshift": 0.5})
        r2 = model.compute({"z_redshift": 2.0})
        assert r2["scale_factor"] < r1["scale_factor"]

    def test_age_universe_reasonable(self, model):
        result = model.compute({"z_redshift": 0.0})
        # Planck 2018 value ~13.8 Gyr; accept range 10–20 Gyr
        assert 10.0 < result["age_universe_gyr"] < 20.0

    def test_samawat_score_range(self, model):
        result = model.compute({"z_redshift": 0.5})
        assert 0.0 < result["samawat_score"] < 1.0

    def test_hubble_rate_positive(self, model):
        result = model.compute({"H0": 67.4, "z_redshift": 0.0})
        assert result["hubble_rate"] > 0.0

    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 3
