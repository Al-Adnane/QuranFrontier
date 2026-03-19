#!/usr/bin/env python3
"""Tests for AlWakilTrustDelegation (QSM-596)."""
import pytest
from science.al_wakil_trust_delegation.al_wakil_trust_delegation import AlWakilTrustDelegation


class TestAlWakilTrustDelegation:

    @pytest.fixture
    def model(self):
        return AlWakilTrustDelegation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-596"
        assert model.name is not None
        assert model.framework is not None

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
        result = model.compute({"tau": 1.0})
        for key in ("tawakkul_score", "agent_choice", "principal_choice", "alignment", "agency_cost"):
            assert key in result

    def test_full_trust_aligns(self, model):
        result = model.compute({"u_principal": [0.2, 0.8, 0.5], "u_self": [0.9, 0.3, 0.5], "tau": 1.0})
        assert result["alignment"] is True
        assert result["agency_cost"] < 1e-10

    def test_zero_agency_cost_full_trust(self, model):
        result = model.compute({"u_principal": [0.1, 0.9], "u_self": [0.9, 0.1], "tau": 1.0})
        assert result["agency_cost"] < 1e-10

    def test_tawakkul_clamped(self, model):
        result = model.compute({"tau": 1.5})
        assert result["tawakkul_score"] <= 1.0

    def test_delegation_eff_range(self, model):
        result = model.compute({"tau": 1.0})
        assert 0.0 <= result["delegation_eff"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
