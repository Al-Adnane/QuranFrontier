#!/usr/bin/env python3
"""Tests for the TartilRecitationAcoustic module (QSM-082)."""
import pytest
import math
from research.science.unclassified.tartil_recitation_acoustic.tartil_recitation_acoustic import TartilRecitationAcoustic


class TestTartilRecitationAcoustic:

    @pytest.fixture
    def model(self):
        return TartilRecitationAcoustic()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-082"
        assert model.islamic_source is not None
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert isinstance(structs, list)
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert isinstance(eqs, list)
        assert len(eqs) > 0

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"syllable_durations": [300.0, 350.0], "pause_lengths": [200.0]})
        assert "tartil_rhythm_index" in result
        assert "prosodic_regularity" in result
        assert "spectral_entropy" in result
        assert "tajweed_score" in result

    def test_tartil_index_range(self, model):
        result = model.compute({"syllable_durations": [300.0, 350.0, 320.0], "pause_lengths": [150.0]})
        assert 0.0 <= result["tartil_rhythm_index"] <= 1.0

    def test_perfect_regularity(self, model):
        """Constant durations give prosodic_regularity = 1."""
        result = model.compute({"syllable_durations": [300.0, 300.0, 300.0, 300.0]})
        assert abs(result["prosodic_regularity"] - 1.0) < 1e-9

    def test_variable_durations_lower_regularity(self, model):
        regular = model.compute({"syllable_durations": [300.0, 300.0, 300.0]})
        irregular = model.compute({"syllable_durations": [100.0, 600.0, 200.0, 800.0]})
        assert regular["prosodic_regularity"] > irregular["prosodic_regularity"]

    def test_tajweed_score_all_in_range(self, model):
        result = model.compute({"syllable_durations": [200.0, 300.0, 400.0, 500.0]})
        assert abs(result["tajweed_score"] - 1.0) < 1e-9

    def test_tajweed_score_none_in_range(self, model):
        result = model.compute({"syllable_durations": [50.0, 60.0, 70.0]})  # below range
        assert result["tajweed_score"] == 0.0

    def test_spectral_entropy_range(self, model):
        result = model.compute({"syllable_durations": [300.0, 250.0, 400.0, 350.0]})
        assert 0.0 <= result["spectral_entropy"] <= 1.0

    def test_dft_constant_signal(self, model):
        """DFT of constant sequence has energy only at DC."""
        X = model._dft([2.0, 2.0, 2.0, 2.0])
        assert abs(abs(X[0]) - 8.0) < 1e-9
        assert abs(X[1]) < 1e-9
        assert abs(X[2]) < 1e-9

    def test_compute_empty_durations(self, model):
        result = model.compute({"syllable_durations": [], "pause_lengths": []})
        assert isinstance(result, dict)
        assert 0.0 <= result["tartil_rhythm_index"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result

    def test_custom_config(self):
        custom = TartilRecitationAcoustic(config={"tartil_syllable_range": (200.0, 500.0)})
        result = custom.compute({"syllable_durations": [250.0, 350.0, 450.0]})
        assert result["tajweed_score"] == pytest.approx(1.0)

    def test_pause_quality_effect(self, model):
        good_pauses = model.compute({
            "syllable_durations": [300.0, 300.0],
            "pause_lengths": [200.0, 300.0]
        })
        bad_pauses = model.compute({
            "syllable_durations": [300.0, 300.0],
            "pause_lengths": [10.0, 20.0]
        })
        assert good_pauses["tartil_rhythm_index"] >= bad_pauses["tartil_rhythm_index"]
