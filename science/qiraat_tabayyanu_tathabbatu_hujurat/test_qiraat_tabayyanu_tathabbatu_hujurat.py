#!/usr/bin/env python3
"""Tests for QiraatTabayyanuTathabbatu (QSM-702)."""
import pytest
from science.qiraat_tabayyanu_tathabbatu_hujurat.qiraat_tabayyanu_tathabbatu_hujurat import (
    QiraatTabayyanuTathabbatu,
)


class TestQiraatTabayyanuTathabbatu:

    @pytest.fixture
    def model(self):
        return QiraatTabayyanuTathabbatu()

    def test_initialization(self, model):
        assert model.model_id == "QSM-702"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الحجرات" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("epistemic" in s.lower() or "information" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"reading": "tabayyanu", "evidence_strength": 0.7})
        for key in ("action", "epistemic_state", "information_gain", "confidence"):
            assert key in result

    def test_tabayyanu_higher_ig(self, model):
        r_tab = model.compute({"reading": "tabayyanu", "evidence_strength": 0.8})
        r_tha = model.compute({"reading": "tathabbatu", "evidence_strength": 0.8})
        assert r_tab["information_gain"] > r_tha["information_gain"]

    def test_tathabbatu_confidence_bonus(self, model):
        r_tab = model.compute({"reading": "tabayyanu", "evidence_strength": 0.6})
        r_tha = model.compute({"reading": "tathabbatu", "evidence_strength": 0.6})
        assert r_tha["confidence"] >= r_tab["confidence"]

    def test_information_gain_bounded(self, model):
        result = model.compute({"reading": "tabayyanu", "evidence_strength": 1.0})
        assert 0.0 <= result["information_gain"] <= 1.0

    def test_confidence_bounded(self, model):
        result = model.compute({"reading": "tathabbatu", "evidence_strength": 1.0})
        assert 0.0 <= result["confidence"] <= 1.0

    def test_zero_evidence(self, model):
        result = model.compute({"reading": "tabayyanu", "evidence_strength": 0.0})
        assert result["information_gain"] == 0.0

    def test_tabayyanu_action(self, model):
        result = model.compute({"reading": "tabayyanu"})
        assert result["action"] == "seek_clarification"

    def test_tathabbatu_action(self, model):
        result = model.compute({"reading": "tathabbatu"})
        assert result["action"] == "stabilize_and_verify"

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["action"] == "seek_clarification"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
