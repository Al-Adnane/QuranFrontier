#!/usr/bin/env python3
"""Tests for RiyaCostlySignaling (QSM-443)."""
import pytest
from science.riya_costly_signaling.riya_costly_signaling import RiyaCostlySignaling


class TestRiyaCostlySignaling:

    @pytest.fixture
    def model(self):
        return RiyaCostlySignaling()

    def test_initialization(self, model):
        assert model.model_id == "QSM-443"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("signal" in s.lower() or "equilibrium" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_agents": 5, "signal_costs": [0.5]*5,
                                 "signal_benefits": [0.5]*5})
        for key in ("separating_equilibrium", "riya_agents", "honest_agents", "riya_score"):
            assert key in result

    def test_high_costs_separating(self, model):
        result = model.compute({"n_agents": 5, "signal_costs": [1.0]*5,
                                 "signal_benefits": [0.5]*5})
        assert result["separating_equilibrium"] is True

    def test_low_costs_riya(self, model):
        result = model.compute({"n_agents": 5, "signal_costs": [0.01]*5,
                                 "signal_benefits": [0.5]*5})
        assert result["riya_agents"] > 0

    def test_agent_counts_sum(self, model):
        result = model.compute({"n_agents": 8, "signal_costs": [0.3]*8,
                                 "signal_benefits": [0.5]*8})
        assert result["riya_agents"] + result["honest_agents"] == 8

    def test_riya_score_range(self, model):
        result = model.compute({"n_agents": 10})
        assert 0.0 <= result["riya_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-443"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_default_compute(self, model):
        result = model.compute({})
        assert isinstance(result["riya_score"], float)
