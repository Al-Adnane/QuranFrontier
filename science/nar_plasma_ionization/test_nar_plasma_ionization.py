#!/usr/bin/env python3
"""Tests for NarPlasmaIonization (QSM-676)."""
import pytest
from science.nar_plasma_ionization.nar_plasma_ionization import NarPlasmaIonization


class TestNarPlasmaIonization:

    @pytest.fixture
    def model(self):
        return NarPlasmaIonization()

    def test_initialization(self, model):
        assert model.model_id == "QSM-676"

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
        for key in ("degree_ionization", "is_plasma", "saha_ratio"):
            assert key in result

    def test_higher_T_more_ionized(self, model):
        r_low = model.compute({"temperature_K": 5000})
        r_high = model.compute({"temperature_K": 20000})
        assert r_high["degree_ionization"] >= r_low["degree_ionization"]

    def test_high_T_is_plasma(self, model):
        result = model.compute({"temperature_K": 12000})
        assert result["is_plasma"] is True

    def test_low_T_not_plasma(self, model):
        result = model.compute({"temperature_K": 5000})
        assert result["is_plasma"] is False

    def test_alpha_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["degree_ionization"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
