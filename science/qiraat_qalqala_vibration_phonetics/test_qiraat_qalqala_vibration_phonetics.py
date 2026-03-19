#!/usr/bin/env python3
"""Tests for QiraatQalqalaVibrationPhonetics (QSM-718)."""
import pytest
from science.qiraat_qalqala_vibration_phonetics.qiraat_qalqala_vibration_phonetics import (
    QiraatQalqalaVibrationPhonetics,
)


class TestQiraatQalqalaVibrationPhonetics:

    @pytest.fixture
    def model(self):
        return QiraatQalqalaVibrationPhonetics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-718"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "القلقلة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("vibration" in s.lower() or "qalqala" in s.lower() or "Qalqala" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"qalqala_letter": "q", "position": "medial", "intensity": "sughra"})
        for key in ("vibration_level", "frequency_hz", "duration_ms", "echo_quality"):
            assert key in result

    def test_kubra_vibration_level(self, model):
        result = model.compute({"qalqala_letter": "q", "position": "final_sukun", "intensity": "kubra"})
        assert result["vibration_level"] == 1.0

    def test_kubra_duration(self, model):
        result = model.compute({"qalqala_letter": "q", "position": "final_sukun", "intensity": "kubra"})
        assert result["duration_ms"] == 50.0

    def test_sughra_vibration_level(self, model):
        result = model.compute({"qalqala_letter": "b", "position": "medial", "intensity": "sughra"})
        assert result["vibration_level"] == 0.5

    def test_sughra_duration(self, model):
        result = model.compute({"qalqala_letter": "b", "position": "medial", "intensity": "sughra"})
        assert result["duration_ms"] == 20.0

    def test_qaf_lower_frequency_than_ba(self, model):
        r_q = model.compute({"qalqala_letter": "q", "position": "medial", "intensity": "sughra"})
        r_b = model.compute({"qalqala_letter": "b", "position": "medial", "intensity": "sughra"})
        assert r_q["frequency_hz"] < r_b["frequency_hz"]

    def test_frequency_positive(self, model):
        result = model.compute({"qalqala_letter": "j", "position": "medial", "intensity": "sughra"})
        assert result["frequency_hz"] > 0.0

    def test_echo_quality_string(self, model):
        result = model.compute({"qalqala_letter": "d", "position": "medial", "intensity": "sughra"})
        assert isinstance(result["echo_quality"], str)
        assert len(result["echo_quality"]) > 0

    def test_vibration_level_in_range(self, model):
        for intensity in ("sughra", "kubra"):
            result = model.compute({"qalqala_letter": "q", "position": "medial", "intensity": intensity})
            assert 0.0 <= result["vibration_level"] <= 1.0

    def test_arabic_letter_qaf(self, model):
        result = model.compute({"qalqala_letter": "ق", "position": "final_sukun", "intensity": "kubra"})
        assert result["frequency_hz"] == 100.0

    def test_arabic_letter_ba(self, model):
        result = model.compute({"qalqala_letter": "ب", "position": "medial", "intensity": "sughra"})
        assert result["frequency_hz"] == 150.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
