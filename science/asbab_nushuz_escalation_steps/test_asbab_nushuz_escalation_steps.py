#!/usr/bin/env python3
"""Tests for AsbabNushuzEscalationSteps (QSM-744)."""
import pytest
from science.asbab_nushuz_escalation_steps.asbab_nushuz_escalation_steps import (
    AsbabNushuzEscalationSteps,
)


class TestAsbabNushuzEscalationSteps:

    @pytest.fixture
    def model(self):
        return AsbabNushuzEscalationSteps()

    def test_initialization(self, model):
        assert model.model_id == "QSM-744"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "النساء" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"nushuz_level": 0.5, "step": 1})
        for key in ("prescribed_action", "severity", "effectiveness_prob", "next_step"):
            assert key in result

    def test_step1_verbal_counsel(self, model):
        result = model.compute({"step": 1})
        assert result["prescribed_action"] == "verbal_counsel"
        assert result["effectiveness_prob"] == 0.5

    def test_step2_separate_beds(self, model):
        result = model.compute({"step": 2})
        assert result["prescribed_action"] == "separate_beds"
        assert result["effectiveness_prob"] == 0.7

    def test_step3_light_admonishment(self, model):
        result = model.compute({"step": 3})
        assert result["prescribed_action"] == "light_admonishment"
        assert result["effectiveness_prob"] == 0.85

    def test_step3_no_next_step(self, model):
        result = model.compute({"step": 3})
        assert result["next_step"] is None

    def test_step1_has_next_step(self, model):
        result = model.compute({"step": 1})
        assert result["next_step"] is not None

    def test_monotone_effectiveness(self, model):
        e1 = model.compute({"step": 1})["effectiveness_prob"]
        e2 = model.compute({"step": 2})["effectiveness_prob"]
        e3 = model.compute({"step": 3})["effectiveness_prob"]
        assert e1 < e2 < e3

    def test_invalid_step_clamped(self, model):
        result = model.compute({"step": 10})
        assert result["prescribed_action"] == "light_admonishment"

    def test_verify(self, model):
        assert model.verify()["valid"] is True
