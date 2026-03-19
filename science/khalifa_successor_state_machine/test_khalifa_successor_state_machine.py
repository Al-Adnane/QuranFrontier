#!/usr/bin/env python3
"""Tests for KhalifaSuccessorStateMachine (QSM-538)."""
import pytest
from science.khalifa_successor_state_machine.khalifa_successor_state_machine import (
    KhalifaSuccessorStateMachine,
)


class TestKhalifaSuccessorStateMachine:

    @pytest.fixture
    def model(self):
        return KhalifaSuccessorStateMachine()

    def test_initialization(self, model):
        assert model.model_id == "QSM-538"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures_count(self, model):
        assert len(model.get_mathematical_structures()) >= 3

    def test_key_equations_count(self, model):
        assert len(model.get_key_equations()) >= 2

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("final_state", "final_output", "trajectory", "accepted"):
            assert key in result

    def test_tawbah_from_straying(self, model):
        result = model.compute({"initial_state": "straying", "input_sequence": ["tawbah"]})
        assert result["final_state"] == "repentant"

    def test_worship_from_repentant(self, model):
        result = model.compute({"initial_state": "repentant", "input_sequence": ["worship"]})
        assert result["final_state"] == "righteous"
        assert result["accepted"] is True

    def test_transgress_from_righteous(self, model):
        result = model.compute({"initial_state": "righteous", "input_sequence": ["transgress"]})
        assert result["final_state"] == "transgressing"
        assert result["accepted"] is False

    def test_output_range(self, model):
        result = model.compute({"initial_state": "righteous", "input_sequence": ["worship"]})
        assert 0.0 <= result["final_output"] <= 1.0

    def test_trajectory_length(self, model):
        result = model.compute({"initial_state": "straying", "input_sequence": ["tawbah", "worship"]})
        assert len(result["trajectory"]) == 3

    def test_righteous_stays_righteous(self, model):
        result = model.compute({"initial_state": "righteous", "input_sequence": ["worship", "service"]})
        assert result["final_state"] == "righteous"

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["final_state"] in model.STATES

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-538"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
