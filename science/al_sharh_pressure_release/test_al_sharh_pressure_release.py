#!/usr/bin/env python3
"""Tests for AlSharhPressureRelease (QSM-394)."""
import pytest
from science.al_sharh_pressure_release.al_sharh_pressure_release import AlSharhPressureRelease


class TestAlSharhPressureRelease:

    @pytest.fixture
    def model(self):
        return AlSharhPressureRelease()

    def test_initialization(self, model):
        assert model.model_id == "QSM-394"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("pressure" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"pressure": 10.0, "relief_threshold": 5.0})
        for key in ("pressure_history", "relief_events", "final_pressure", "sharh_score"):
            assert key in result

    def test_pressure_decreases_above_threshold(self, model):
        result = model.compute({"pressure": 10.0, "relief_threshold": 2.0,
                                "relief_rate": 1.0, "n_steps": 50})
        assert result["final_pressure"] < 10.0

    def test_no_relief_below_threshold(self, model):
        result = model.compute({"pressure": 1.0, "relief_threshold": 5.0, "n_steps": 20})
        assert result["relief_events"] == 0

    def test_sharh_score_range(self, model):
        result = model.compute({"pressure": 8.0, "relief_threshold": 3.0})
        assert 0.0 <= result["sharh_score"] <= 1.0

    def test_history_length(self, model):
        result = model.compute({"n_steps": 30})
        assert len(result["pressure_history"]) == 31

    def test_higher_rate_more_relief(self, model):
        r_slow = model.compute({"pressure": 10.0, "relief_threshold": 2.0,
                                "relief_rate": 0.1, "n_steps": 50})
        r_fast = model.compute({"pressure": 10.0, "relief_threshold": 2.0,
                                "relief_rate": 2.0, "n_steps": 50})
        assert r_fast["final_pressure"] <= r_slow["final_pressure"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-394"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "94" in model.islamic_source
