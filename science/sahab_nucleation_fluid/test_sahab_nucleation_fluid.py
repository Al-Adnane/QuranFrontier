#!/usr/bin/env python3
"""Tests for SahabNucleationFluid (QSM-689)."""
import pytest
from science.sahab_nucleation_fluid.sahab_nucleation_fluid import SahabNucleationFluid


class TestSahabNucleationFluid:

    @pytest.fixture
    def model(self):
        return SahabNucleationFluid()

    def test_initialization(self, model):
        assert model.model_id == "QSM-689"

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
        for key in ("critical_radius_nm", "nucleation_barrier_J", "supersaturation"):
            assert key in result

    def test_higher_S_smaller_r_star(self, model):
        r1 = model.compute({"supersaturation": 1.05})
        r2 = model.compute({"supersaturation": 1.5})
        assert r2["critical_radius_nm"] < r1["critical_radius_nm"]

    def test_r_star_positive(self, model):
        result = model.compute({})
        assert result["critical_radius_nm"] > 0

    def test_barrier_positive(self, model):
        result = model.compute({})
        assert result["nucleation_barrier_J"] > 0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
