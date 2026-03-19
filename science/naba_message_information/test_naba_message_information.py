#!/usr/bin/env python3
"""Tests for NabaMessageInformation (QSM-613)."""
import pytest
from science.naba_message_information.naba_message_information import NabaMessageInformation


class TestNabaMessageInformation:

    @pytest.fixture
    def model(self):
        return NabaMessageInformation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-613"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("self_information", "ensemble_entropy", "naba_score", "is_naba", "redundancy"):
            assert key in result

    def test_half_prob_one_bit(self, model):
        result = model.compute({"event_prob": 0.5})
        assert abs(result["self_information"] - 1.0) < 1e-9

    def test_rare_event_more_info(self, model):
        r_rare = model.compute({"event_prob": 0.001})
        r_common = model.compute({"event_prob": 0.5})
        assert r_rare["self_information"] > r_common["self_information"]

    def test_self_info_nonneg(self, model):
        result = model.compute({"event_prob": 0.9})
        assert result["self_information"] >= 0.0

    def test_naba_score_range(self, model):
        result = model.compute({"event_prob": 0.001})
        assert 0.0 <= result["naba_score"] < 1.0

    def test_entropy_nonneg(self, model):
        result = model.compute({})
        assert result["ensemble_entropy"] >= 0.0

    def test_redundancy_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["redundancy"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
