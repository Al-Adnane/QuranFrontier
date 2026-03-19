#!/usr/bin/env python3
"""Tests for AlAsrEntropyArrow (QSM-403)."""
import pytest
from science.al_asr_entropy_arrow.al_asr_entropy_arrow import AlAsrEntropyArrow


class TestAlAsrEntropyArrow:

    @pytest.fixture
    def model(self):
        return AlAsrEntropyArrow()

    def test_initialization(self, model):
        assert model.model_id == "QSM-403"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("entropy" in s.lower() or "second law" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"initial_entropy": 1.0, "n_steps": 20, "entropy_rate": 0.1})
        for key in ("entropy_history", "total_increase", "time_irreversibility", "asr_score"):
            assert key in result

    def test_entropy_monotone_increasing(self, model):
        result = model.compute({"initial_entropy": 1.0, "n_steps": 30, "entropy_rate": 0.2})
        hist = result["entropy_history"]
        assert all(hist[i] <= hist[i+1] for i in range(len(hist)-1))

    def test_total_increase_correct(self, model):
        result = model.compute({"initial_entropy": 2.0, "n_steps": 10, "entropy_rate": 0.5})
        assert abs(result["total_increase"] - 5.0) < 0.001

    def test_history_length(self, model):
        result = model.compute({"n_steps": 25})
        assert len(result["entropy_history"]) == 26

    def test_asr_score_range(self, model):
        result = model.compute({"initial_entropy": 1.0, "entropy_rate": 0.1})
        assert 0.0 <= result["asr_score"] <= 1.0

    def test_higher_rate_higher_increase(self, model):
        r_slow = model.compute({"initial_entropy": 1.0, "n_steps": 10, "entropy_rate": 0.1})
        r_fast = model.compute({"initial_entropy": 1.0, "n_steps": 10, "entropy_rate": 1.0})
        assert r_fast["total_increase"] > r_slow["total_increase"]

    def test_zero_rate_no_increase(self, model):
        result = model.compute({"initial_entropy": 5.0, "n_steps": 20, "entropy_rate": 0.0})
        assert result["total_increase"] == 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-403"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "103" in model.islamic_source
