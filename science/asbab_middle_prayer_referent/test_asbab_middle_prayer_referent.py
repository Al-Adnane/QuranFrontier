#!/usr/bin/env python3
"""Tests for AsbabMiddlePrayerReferent (QSM-742)."""
import math
import pytest
from science.asbab_middle_prayer_referent.asbab_middle_prayer_referent import (
    AsbabMiddlePrayerReferent,
)


class TestAsbabMiddlePrayerReferent:

    @pytest.fixture
    def model(self):
        return AsbabMiddlePrayerReferent()

    def test_initialization(self, model):
        assert model.model_id == "QSM-742"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "البقرة" in model.islamic_source

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"evidence": ["asr"], "hadith_sources": 3})
        for key in ("resolved_prayer", "posterior_probs", "information_gain", "consensus_level"):
            assert key in result

    def test_asr_resolves_with_evidence(self, model):
        result = model.compute({"evidence": ["asr"], "hadith_sources": 5})
        assert result["resolved_prayer"] == "asr"

    def test_posterior_sums_to_one(self, model):
        result = model.compute({"evidence": ["asr"], "hadith_sources": 3})
        total = sum(result["posterior_probs"].values())
        assert abs(total - 1.0) < 1e-9

    def test_all_candidates_present(self, model):
        result = model.compute({"evidence": ["asr"]})
        assert set(result["posterior_probs"].keys()) == set(model.CANDIDATES)

    def test_information_gain_non_negative(self, model):
        result = model.compute({"evidence": ["asr"], "hadith_sources": 3})
        assert result["information_gain"] >= 0.0

    def test_consensus_level_valid(self, model):
        result = model.compute({"evidence": ["asr"], "hadith_sources": 5})
        assert result["consensus_level"] in ("strong", "moderate", "weak")

    def test_posterior_probabilities_valid(self, model):
        result = model.compute({"evidence": ["dhuhr"]})
        for v in result["posterior_probs"].values():
            assert 0.0 <= v <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True
