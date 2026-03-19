#!/usr/bin/env python3
"""Tests for NufurRepulsionExcitationThreshold (QSM-541)."""
import math
import pytest
from science.nufur_repulsion_excitation_threshold.nufur_repulsion_excitation_threshold import (
    NufurRepulsionExcitationThreshold,
)


class TestNufurRepulsionExcitationThreshold:

    @pytest.fixture
    def model(self):
        return NufurRepulsionExcitationThreshold()

    def test_initialization(self, model):
        assert model.model_id == "QSM-541"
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
        for key in ("firing_rate", "threshold_crossed", "repulsion_strength", "threshold_gap"):
            assert key in result

    def test_sub_threshold_no_firing(self, model):
        result = model.compute({"V_m": 0.3, "theta_repel": 0.5})
        assert result["firing_rate"] == 0.0
        assert result["threshold_crossed"] is False

    def test_above_threshold_fires(self, model):
        result = model.compute({"V_m": 0.6, "theta_repel": 0.5})
        assert result["firing_rate"] > 0
        assert result["threshold_crossed"] is True

    def test_at_threshold_max_rate(self, model):
        result = model.compute({"V_m": 0.5, "theta_repel": 0.5, "A": 2.0})
        assert abs(result["firing_rate"] - 2.0) < 1e-9

    def test_repulsion_in_range(self, model):
        result = model.compute({"V_m": 0.7, "theta_repel": 0.5})
        assert 0.0 <= result["repulsion_strength"] <= 1.0

    def test_threshold_gap_calculation(self, model):
        result = model.compute({"V_m": 0.8, "theta_repel": 0.5})
        assert abs(result["threshold_gap"] - 0.3) < 1e-9

    def test_firing_rate_decreases_above_threshold(self, model):
        r1 = model.compute({"V_m": 0.5, "theta_repel": 0.5, "A": 1.0, "tau": 0.1})
        r2 = model.compute({"V_m": 0.7, "theta_repel": 0.5, "A": 1.0, "tau": 0.1})
        assert r2["firing_rate"] < r1["firing_rate"]

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["threshold_crossed"] is True

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-541"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
