#!/usr/bin/env python3
"""Tests for MorphoWaznAgentPatientTypes (QSM-769)."""
import pytest
from science.morpho_wazn_agent_patient_types.morpho_wazn_agent_patient_types import (
    MorphoWaznAgentPatientTypes,
)


class TestMorphoWaznAgentPatientTypes:

    @pytest.fixture
    def model(self):
        return MorphoWaznAgentPatientTypes()

    def test_initialization(self, model):
        assert model.model_id == "QSM-769"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"root": "k-t-b", "wazn": "faail"})
        for key in ("semantic_role", "arity", "intensity", "state_vs_action"):
            assert key in result

    def test_faail_agent(self, model):
        result = model.compute({"root": "k-t-b", "wazn": "faail"})
        assert result["semantic_role"] == "active_agent"
        assert result["state_vs_action"] == "action"
        assert result["arity"] == 1

    def test_mafuul_patient(self, model):
        result = model.compute({"root": "k-t-b", "wazn": "mafuul"})
        assert result["semantic_role"] == "passive_patient"
        assert result["arity"] == 0

    def test_faaaal_intensive(self, model):
        result = model.compute({"root": "q-t-l", "wazn": "faaaal"})
        assert result["intensity"] == 1.0

    def test_faiil_state(self, model):
        result = model.compute({"root": "h-s-n", "wazn": "faiil"})
        assert result["state_vs_action"] == "state"

    def test_invalid_wazn_defaults(self, model):
        result = model.compute({"root": "x-x-x", "wazn": "invalid"})
        assert result["semantic_role"] == "active_agent"

    def test_fail_wazn(self, model):
        result = model.compute({"root": "k-t-b", "wazn": "fail"})
        assert result["semantic_role"] == "event_abstract"

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0
