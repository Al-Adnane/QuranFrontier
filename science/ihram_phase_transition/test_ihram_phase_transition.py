#!/usr/bin/env python3
"""Tests for IhramPhaseTransition (QSM-207)."""
import math
import pytest
from science.ihram_phase_transition.ihram_phase_transition import IhramPhaseTransition


class TestIhramPhaseTransition:

    @pytest.fixture
    def model(self):
        return IhramPhaseTransition()

    def test_initialization(self, model):
        assert model.model_id == "QSM-207"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Gibbs" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({})
        for key in ("gibbs_free_energy", "spontaneous", "equilibrium_temp", "phase", "ihram_score"):
            assert key in result

    def test_gibbs_formula(self, model):
        result = model.compute({"temperature": 300.0, "enthalpy_change": 1000.0, "entropy_change": 5.0})
        expected = 1000.0 - 300.0 * 5.0
        assert abs(result["gibbs_free_energy"] - expected) < 1e-9

    def test_spontaneous_when_negative_gibbs(self, model):
        result = model.compute({"temperature": 300.0, "enthalpy_change": -5000.0, "entropy_change": 10.0})
        assert result["spontaneous"] is True
        assert result["phase"] == "ihram"

    def test_not_spontaneous_when_positive_gibbs(self, model):
        result = model.compute({"temperature": 300.0, "enthalpy_change": 5000.0, "entropy_change": -10.0})
        assert result["spontaneous"] is False
        assert result["phase"] == "tahallul"

    def test_ihram_score_range(self, model):
        result = model.compute({})
        assert 0.0 < result["ihram_score"] < 1.0

    def test_equilibrium_temp_formula(self, model):
        result = model.compute({"enthalpy_change": 6000.0, "entropy_change": 20.0})
        assert abs(result["equilibrium_temp"] - 300.0) < 1e-9

    def test_negative_gibbs_score_above_half(self, model):
        # Negative ΔG → sigmoid > 0.5
        result = model.compute({"temperature": 300.0, "enthalpy_change": -50000.0, "entropy_change": 10.0})
        assert result["ihram_score"] > 0.5

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "ihram" in model.islamic_source.lower() or "Hajj" in model.islamic_source
