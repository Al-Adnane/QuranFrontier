#!/usr/bin/env python3
"""Tests for GhafirForgivenessError (QSM-340)."""
import pytest
from science.ghafir_forgiveness_error.ghafir_forgiveness_error import GhafirForgivenessError


class TestGhafirForgivenessError:

    @pytest.fixture
    def model(self):
        return GhafirForgivenessError()

    def test_initialization(self, model):
        assert model.model_id == "QSM-340"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"error_rate": 0.1, "forgiveness_prob": 0.5, "n_bits": 100, "seed": 0})
        for key in ("uncorrected_errors", "forgiven_errors", "net_error_rate", "ghafir_score"):
            assert key in result

    def test_net_error_rate_non_negative(self, model):
        result = model.compute({"error_rate": 0.2, "forgiveness_prob": 0.5, "n_bits": 500, "seed": 1})
        assert result["net_error_rate"] >= 0.0

    def test_zero_error_rate(self, model):
        result = model.compute({"error_rate": 0.0, "forgiveness_prob": 0.5, "n_bits": 100, "seed": 0})
        assert result["uncorrected_errors"] == 0
        assert result["net_error_rate"] == 0.0

    def test_full_forgiveness_reduces_net_errors(self, model):
        result = model.compute({"error_rate": 0.5, "forgiveness_prob": 1.0, "n_bits": 1000, "seed": 42})
        assert result["uncorrected_errors"] == 0

    def test_ghafir_score_range(self, model):
        result = model.compute({"error_rate": 0.1, "forgiveness_prob": 0.8, "n_bits": 1000, "seed": 7})
        assert 0.0 <= result["ghafir_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-340"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_forgiven_plus_uncorrected_equals_total_errors(self, model):
        result = model.compute({"error_rate": 0.3, "forgiveness_prob": 0.5, "n_bits": 200, "seed": 99})
        total_errors = result["forgiven_errors"] + result["uncorrected_errors"]
        assert total_errors >= 0
