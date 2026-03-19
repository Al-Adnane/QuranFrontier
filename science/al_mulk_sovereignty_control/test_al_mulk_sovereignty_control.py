#!/usr/bin/env python3
"""Tests for AlMulkSovereigntyControl (QSM-367)."""
import pytest
from science.al_mulk_sovereignty_control.al_mulk_sovereignty_control import AlMulkSovereigntyControl


class TestAlMulkSovereigntyControl:

    @pytest.fixture
    def model(self):
        return AlMulkSovereigntyControl()

    def test_initialization(self, model):
        assert model.model_id == "QSM-367"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert any("x_{t+1}" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("final_state", "control_effort", "stability_margin", "mulk_score"):
            assert key in result

    def test_stable_control_positive_margin(self, model):
        result = model.compute({"control_gain": 0.5, "A": 0.9, "B": 1.0, "disturbance": 0.0})
        assert result["stability_margin"] > 0

    def test_mulk_score_range(self, model):
        result = model.compute({"control_gain": 0.5, "A": 0.9, "B": 1.0})
        assert 0.0 <= result["mulk_score"] <= 1.0

    def test_higher_gain_less_state(self, model):
        r_low = model.compute({"control_gain": 0.1, "A": 0.9, "B": 1.0, "disturbance": 0.0, "n_steps": 100})
        r_high = model.compute({"control_gain": 0.8, "A": 0.9, "B": 1.0, "disturbance": 0.0, "n_steps": 100})
        assert abs(r_high["final_state"]) <= abs(r_low["final_state"])

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-367"
