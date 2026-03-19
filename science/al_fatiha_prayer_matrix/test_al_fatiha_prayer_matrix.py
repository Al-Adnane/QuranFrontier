#!/usr/bin/env python3
"""Tests for AlFatihaPrayerMatrix (QSM-301)."""
import math
import pytest
from science.al_fatiha_prayer_matrix.al_fatiha_prayer_matrix import AlFatihaPrayerMatrix


class TestAlFatihaPrayerMatrix:

    @pytest.fixture
    def model(self):
        return AlFatihaPrayerMatrix()

    def test_initialization(self, model):
        assert model.model_id == "QSM-301"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("7" in s or "Markov" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("P_n" in e or "T" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_cycles": 5})
        for key in ("state_after_n", "absorption_prob", "prayer_score"):
            assert key in result

    def test_state_sums_to_one(self, model):
        result = model.compute({"n_cycles": 10, "initial_state": [1, 0, 0, 0, 0, 0, 0]})
        assert abs(sum(result["state_after_n"]) - 1.0) < 1e-9

    def test_absorption_increases_with_cycles(self, model):
        r1 = model.compute({"n_cycles": 1})
        r2 = model.compute({"n_cycles": 20})
        assert r2["absorption_prob"] >= r1["absorption_prob"]

    def test_prayer_score_range(self, model):
        result = model.compute({"n_cycles": 17})
        assert 0.0 <= result["prayer_score"] <= 1.0

    def test_absorption_prob_range(self, model):
        result = model.compute({"n_cycles": 17})
        assert 0.0 <= result["absorption_prob"] <= 1.0

    def test_already_absorbed(self, model):
        result = model.compute({"n_cycles": 5, "initial_state": [0, 0, 0, 0, 0, 0, 1]})
        assert abs(result["absorption_prob"] - 1.0) < 1e-9

    def test_zero_cycles(self, model):
        result = model.compute({"n_cycles": 0, "initial_state": [1, 0, 0, 0, 0, 0, 0]})
        assert abs(result["state_after_n"][0] - 1.0) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-301"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_default_initial_state(self, model):
        result = model.compute({"n_cycles": 5})
        assert len(result["state_after_n"]) == 7
