#!/usr/bin/env python3
"""Tests for HifzErrorCorrectingCode (QSM-208)."""
import math
import pytest
from science.hifz_error_correcting_code.hifz_error_correcting_code import HifzErrorCorrectingCode


class TestHifzErrorCorrectingCode:

    @pytest.fixture
    def model(self):
        return HifzErrorCorrectingCode()

    def test_initialization(self, model):
        assert model.model_id == "QSM-208"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Hamming" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({})
        for key in ("encoded_length", "hamming_distance", "error_detection_capacity",
                    "error_correction_capacity", "code_rate", "hifz_score"):
            assert key in result

    def test_encoded_length(self, model):
        result = model.compute({"message_bits": [1, 0, 1, 1, 0, 1, 0, 1], "n_redundant": 4})
        assert result["encoded_length"] == 12  # 8 + 4

    def test_code_rate_range(self, model):
        result = model.compute({})
        assert 0.0 < result["code_rate"] <= 1.0

    def test_correction_leq_detection(self, model):
        result = model.compute({})
        assert result["error_correction_capacity"] <= result["error_detection_capacity"]

    def test_hifz_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["hifz_score"] < 1.0

    def test_more_redundant_bits_longer_code(self, model):
        r1 = model.compute({"message_bits": [1, 0, 1], "n_redundant": 2})
        r2 = model.compute({"message_bits": [1, 0, 1], "n_redundant": 6})
        assert r2["encoded_length"] > r1["encoded_length"]

    def test_more_redundant_lower_code_rate(self, model):
        r1 = model.compute({"message_bits": [1, 0, 1, 1], "n_redundant": 1})
        r2 = model.compute({"message_bits": [1, 0, 1, 1], "n_redundant": 8})
        assert r2["code_rate"] < r1["code_rate"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
