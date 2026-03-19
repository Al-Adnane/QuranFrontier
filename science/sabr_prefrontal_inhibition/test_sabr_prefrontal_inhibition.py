#!/usr/bin/env python3
"""Tests for SabrPrefrontalInhibition (QSM-679)."""
import pytest
from science.sabr_prefrontal_inhibition.sabr_prefrontal_inhibition import SabrPrefrontalInhibition


class TestSabrPrefrontalInhibition:

    @pytest.fixture
    def model(self):
        return SabrPrefrontalInhibition()

    def test_initialization(self, model):
        assert model.model_id == "QSM-679"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("inhibitory_signal", "sabr_index", "tau_ms"):
            assert key in result

    def test_higher_pfc_more_sabr(self, model):
        r1 = model.compute({"pfc_weight": 0.1, "pfc_activity": 0.8})
        r2 = model.compute({"pfc_weight": 0.9, "pfc_activity": 0.8})
        assert r2["sabr_index"] >= r1["sabr_index"]

    def test_sabr_index_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["sabr_index"] <= 1.0

    def test_tau_correct(self, model):
        result = model.compute({})
        assert abs(result["tau_ms"] - 200.0) < 1e-9

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
