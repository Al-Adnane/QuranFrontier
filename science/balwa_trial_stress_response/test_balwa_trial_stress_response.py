#!/usr/bin/env python3
"""Tests for BalwaTrialStressResponse (QSM-563)."""
import pytest
from science.balwa_trial_stress_response.balwa_trial_stress_response import BalwaTrialStressResponse


class TestBalwaTrialStressResponse:

    @pytest.fixture
    def model(self):
        return BalwaTrialStressResponse()

    def test_initialization(self, model):
        assert model.model_id == "QSM-563"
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
        for k in ("cortisol_t", "allostatic_load", "is_overloaded",
                  "resilience_score", "recovery_time"):
            assert k in r

    def test_cortisol_positive(self, model):
        r = model.compute({})
        assert r["cortisol_t"] > 0

    def test_resilience_score_range(self, model):
        r = model.compute({})
        assert 0.0 < r["resilience_score"] <= 1.0

    def test_sabar_reduces_cortisol(self, model):
        r_high = model.compute({"sabar": 10.0, "delta_C": 5.0, "t": 0.0})
        r_low = model.compute({"sabar": 0.0, "delta_C": 5.0, "t": 0.0})
        assert r_high["cortisol_t"] < r_low["cortisol_t"]

    def test_allostatic_load_positive(self, model):
        r = model.compute({"biomarkers": [1.5, 1.2], "thresholds": [1.0, 1.0]})
        assert r["allostatic_load"] > 0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
