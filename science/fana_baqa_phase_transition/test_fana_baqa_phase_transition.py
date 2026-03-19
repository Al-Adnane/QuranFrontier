#!/usr/bin/env python3
"""Tests for FanaBaqaPhaseTransition (QSM-212)."""
import math
import pytest
from science.fana_baqa_phase_transition.fana_baqa_phase_transition import FanaBaqaPhaseTransition


class TestFanaBaqaPhaseTransition:

    @pytest.fixture
    def model(self):
        return FanaBaqaPhaseTransition()

    def test_initialization(self, model):
        assert model.model_id == "QSM-212"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Landau" in s or "order" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"temperature": 0.5, "T_critical": 1.0})
        for key in ("free_energy", "order_parameter", "phase", "susceptibility", "fana_baqa_score"):
            assert key in result

    def test_fana_phase_above_Tc(self, model):
        result = model.compute({"temperature": 2.0, "T_critical": 1.0})
        assert result["phase"] == "fana"
        assert result["order_parameter"] == 0.0

    def test_baqa_phase_below_Tc(self, model):
        result = model.compute({"temperature": 0.5, "T_critical": 1.0})
        assert result["phase"] == "baqa"
        assert result["order_parameter"] > 0.0

    def test_score_range(self, model):
        result = model.compute({"temperature": 0.5, "T_critical": 1.0})
        assert 0.0 <= result["fana_baqa_score"] < 1.0

    def test_order_param_increases_deeper_below_Tc(self, model):
        r1 = model.compute({"temperature": 0.8, "T_critical": 1.0})
        r2 = model.compute({"temperature": 0.2, "T_critical": 1.0})
        assert r2["order_parameter"] > r1["order_parameter"]

    def test_susceptibility_positive(self, model):
        result = model.compute({"temperature": 0.5, "T_critical": 1.0})
        assert result["susceptibility"] > 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)

    def test_islamic_source(self, model):
        assert "Ibn Arabi" in model.islamic_source or "fana" in model.islamic_source.lower()
