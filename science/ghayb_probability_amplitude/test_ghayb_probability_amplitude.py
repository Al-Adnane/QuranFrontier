#!/usr/bin/env python3
"""Tests for GhaybProbabilityAmplitude (QSM-556)."""
import pytest
from science.ghayb_probability_amplitude.ghayb_probability_amplitude import GhaybProbabilityAmplitude


class TestGhaybProbabilityAmplitude:

    @pytest.fixture
    def model(self):
        return GhaybProbabilityAmplitude()

    def test_initialization(self, model):
        assert model.model_id == "QSM-556"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        r = model.compute({})
        for k in ("probabilities", "entropy_bits", "ghayb_score",
                  "most_likely", "is_collapsed"):
            assert k in r

    def test_probabilities_sum_one(self, model):
        r = model.compute({"amplitudes": [1.0, 2.0, 3.0]})
        assert abs(sum(r["probabilities"]) - 1.0) < 1e-9

    def test_uniform_max_entropy(self, model):
        r = model.compute({"amplitudes": [1.0, 1.0, 1.0, 1.0]})
        assert abs(r["ghayb_score"] - 1.0) < 1e-9

    def test_collapsed_state(self, model):
        r = model.compute({"amplitudes": [1.0, 0.0]})
        assert r["is_collapsed"] is True

    def test_entropy_non_negative(self, model):
        r = model.compute({"amplitudes": [0.5, 0.5]})
        assert r["entropy_bits"] >= 0

    def test_ghayb_score_range(self, model):
        r = model.compute({"amplitudes": [3.0, 1.0]})
        assert 0.0 <= r["ghayb_score"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
