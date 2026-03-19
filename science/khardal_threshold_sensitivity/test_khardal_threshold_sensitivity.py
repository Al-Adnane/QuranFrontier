#!/usr/bin/env python3
"""Tests for KhardalThresholdSensitivity (QSM-567)."""
import pytest
from science.khardal_threshold_sensitivity.khardal_threshold_sensitivity import KhardalThresholdSensitivity


class TestKhardalThresholdSensitivity:

    @pytest.fixture
    def model(self):
        return KhardalThresholdSensitivity()

    def test_initialization(self, model):
        assert model.model_id == "QSM-567"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        r = model.compute({})
        for k in ("likelihood_ratio", "posterior_H", "posterior_change",
                  "detected", "khardal_score"):
            assert k in r

    def test_lr_positive(self, model):
        r = model.compute({"p_E_given_H": 0.9, "p_E_given_notH": 0.1})
        assert r["likelihood_ratio"] == pytest.approx(9.0)

    def test_posterior_shifts_up(self, model):
        r = model.compute({"prior_H": 0.5, "p_E_given_H": 0.9, "p_E_given_notH": 0.1})
        assert r["posterior_H"] > 0.5

    def test_detected_when_lr_above_epsilon(self, model):
        r = model.compute({"p_E_given_H": 0.9, "p_E_given_notH": 0.1, "epsilon": 1.0})
        assert r["detected"] is True

    def test_not_detected_when_lr_below_epsilon(self, model):
        r = model.compute({"p_E_given_H": 0.1, "p_E_given_notH": 0.9, "epsilon": 2.0})
        assert r["detected"] is False

    def test_khardal_score_range(self, model):
        r = model.compute({})
        assert 0.0 <= r["khardal_score"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
