#!/usr/bin/env python3
"""Tests for AsbabNoCompulsionReligion (QSM-756)."""
import pytest
from science.asbab_no_compulsion_religion.asbab_no_compulsion_religion import (
    AsbabNoCompulsionReligion,
)


class TestAsbabNoCompulsionReligion:

    @pytest.fixture
    def model(self):
        return AsbabNoCompulsionReligion()

    def test_initialization(self, model):
        assert model.model_id == "QSM-756"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "البقرة" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"coerce": False, "initial_belief": 0.5, "years": 5})
        for key in ("final_belief", "resentment", "genuine_acceptance", "nash_strategy"):
            assert key in result

    def test_free_choice_higher_genuine_acceptance(self, model):
        r_c = model.compute({"coerce": True, "initial_belief": 0.5, "years": 10})
        r_f = model.compute({"coerce": False, "initial_belief": 0.5, "years": 10})
        assert r_f["genuine_acceptance"] > r_c["genuine_acceptance"]

    def test_coercion_produces_resentment(self, model):
        result = model.compute({"coerce": True, "years": 5})
        assert result["resentment"] > 0.0

    def test_free_choice_no_resentment(self, model):
        result = model.compute({"coerce": False, "years": 5})
        assert result["resentment"] == 0.0

    def test_nash_strategy_no_compulsion(self, model):
        result = model.compute({"coerce": True})
        assert result["nash_strategy"] == "no_compulsion"

    def test_final_belief_range(self, model):
        result = model.compute({"coerce": False, "initial_belief": 0.4, "years": 5})
        assert 0.0 <= result["final_belief"] <= 1.0

    def test_resentment_range(self, model):
        result = model.compute({"coerce": True, "years": 20})
        assert 0.0 <= result["resentment"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True
