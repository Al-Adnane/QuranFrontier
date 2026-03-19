#!/usr/bin/env python3
"""Tests for YaqinZannCertaintyLadder (QSM-526)."""
import math
import pytest
from science.yaqin_zann_certainty_ladder.yaqin_zann_certainty_ladder import YaqinZannCertaintyLadder


class TestYaqinZannCertaintyLadder:

    @pytest.fixture
    def model(self):
        return YaqinZannCertaintyLadder()

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-526"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Bayesian" in s or "Credence" in s or "KL" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"prior": 0.5, "evidence_strengths": [0.7, 0.8]})
        for key in ("posterior_credence", "epistemic_level", "kl_to_certainty",
                    "log_odds", "trajectory", "level_trajectory"):
            assert key in result

    def test_posterior_in_range(self, model):
        result = model.compute({"prior": 0.5, "evidence_strengths": [0.7, 0.8, 0.9, 0.95]})
        assert 0.0 < result["posterior_credence"] < 1.0

    def test_strong_evidence_raises_credence(self, model):
        result = model.compute({"prior": 0.5, "evidence_strengths": [0.9, 0.95, 0.99]})
        assert result["posterior_credence"] > 0.5

    def test_weak_evidence_lowers_credence(self, model):
        # evidence strength < 0.5 is a likelihood ratio < 1
        result = model.compute({"prior": 0.8, "evidence_strengths": [0.2, 0.2]})
        assert result["posterior_credence"] < 0.8

    def test_yaqin_level_reachable(self, model):
        result = model.compute({"prior": 0.5, "evidence_strengths": [0.999] * 10})
        assert result["epistemic_level"] == "yaqin"

    def test_shakk_at_fifty_percent(self, model):
        result = model.compute({"prior": 0.5, "evidence_strengths": []})
        assert result["epistemic_level"] == "shakk"

    def test_kl_to_certainty_positive(self, model):
        result = model.compute({"prior": 0.5, "evidence_strengths": [0.7, 0.8]})
        assert result["kl_to_certainty"] > 0

    def test_trajectory_length(self, model):
        ev = [0.7, 0.8, 0.9]
        result = model.compute({"prior": 0.5, "evidence_strengths": ev, "n_evidence": 3})
        # prior + 3 evidence steps
        assert len(result["trajectory"]) == 4

    def test_level_trajectory_matches_trajectory(self, model):
        result = model.compute({"prior": 0.5, "evidence_strengths": [0.7, 0.8]})
        assert len(result["level_trajectory"]) == len(result["trajectory"])

    def test_default_inputs(self, model):
        result = model.compute({"prior": 0.5, "evidence_strengths": [0.7, 0.8, 0.9, 0.95], "n_evidence": 4})
        assert isinstance(result["posterior_credence"], float)

    def test_epistemic_levels_valid(self, model):
        valid_levels = {"shakk", "zann", "ghalabat_al_zann", "ilm", "yaqin"}
        result_levels = model.compute({})["level_trajectory"]
        for level in result_levels:
            assert level in valid_levels

    # verify()
    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-526"
