#!/usr/bin/env python3
"""Tests for TarbiyahScaffoldingZpd (QSM-694)."""
import pytest
from science.tarbiyah_scaffolding_zpd.tarbiyah_scaffolding_zpd import TarbiyahScaffoldingZpd


class TestTarbiyahScaffoldingZpd:

    @pytest.fixture
    def model(self):
        return TarbiyahScaffoldingZpd()

    def test_initialization(self, model):
        assert model.model_id == "QSM-694"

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
        for key in ("zpd_width", "final_level", "mastery_reached", "progress_fraction"):
            assert key in result

    def test_zpd_width_correct(self, model):
        result = model.compute({"actual_level": 0.4, "potential_level": 0.7})
        assert abs(result["zpd_width"] - 0.3) < 1e-9

    def test_higher_k_faster(self, model):
        r1 = model.compute({"actual_level": 0.3, "potential_level": 0.8, "learning_rate_k": 0.05})
        r2 = model.compute({"actual_level": 0.3, "potential_level": 0.8, "learning_rate_k": 0.5})
        assert r2["final_level"] >= r1["final_level"]

    def test_progress_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["progress_fraction"] <= 1.0

    def test_trajectory_length(self, model):
        result = model.compute({"time_steps": 10})
        assert len(result["learning_trajectory"]) == 11

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
