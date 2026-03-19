#!/usr/bin/env python3
"""Tests for HudWarningSignalDetection (QSM-311)."""
import pytest
from science.hud_warning_signal_detection.hud_warning_signal_detection import HudWarningSignalDetection


class TestHudWarningSignalDetection:

    @pytest.fixture
    def model(self):
        return HudWarningSignalDetection()

    def test_initialization(self, model):
        assert model.model_id == "QSM-311"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("d'" in s or "discriminab" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("d_prime", "hit_rate", "false_alarm_rate", "auc", "hud_score"):
            assert key in result

    def test_d_prime_positive_for_good_signal(self, model):
        result = model.compute({
            "signal_values": [5.0, 6.0, 5.5],
            "noise_values": [0.5, 1.0, 0.8],
        })
        assert result["d_prime"] > 0

    def test_hit_rate_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["hit_rate"] <= 1.0

    def test_false_alarm_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["false_alarm_rate"] <= 1.0

    def test_auc_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["auc"] <= 1.0

    def test_hud_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["hud_score"] <= 1.0

    def test_perfect_separation(self, model):
        result = model.compute({
            "signal_values": [10.0, 11.0, 12.0],
            "noise_values": [0.0, 1.0, 0.5],
            "threshold": 5.0,
        })
        assert result["hit_rate"] == 1.0
        assert result["false_alarm_rate"] == 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-311"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_auc_above_chance_for_separable(self, model):
        result = model.compute({
            "signal_values": [4.0, 5.0, 6.0],
            "noise_values": [0.0, 1.0, 2.0],
        })
        assert result["auc"] > 0.5
