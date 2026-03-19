#!/usr/bin/env python3
"""Tests for BalaghaInformationDensity (QSM-223)."""
import math
import pytest
from science.balagha_information_density.balagha_information_density import BalaghaInformationDensity


class TestBalaghaInformationDensity:

    @pytest.fixture
    def model(self):
        return BalaghaInformationDensity()

    def test_initialization(self, model):
        assert model.model_id == "QSM-223"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "balagha" in model.islamic_source.lower()

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("entropy" in s.lower() or "H(X)" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"text_tokens": ["a", "b", "c"]})
        for key in ("entropy", "unique_ratio", "compression_ratio", "mutual_info", "balagha_score"):
            assert key in result

    def test_constant_sequence_zero_entropy(self, model):
        result = model.compute({"text_tokens": ["god", "god", "god", "god"]})
        assert abs(result["entropy"]) < 1e-9

    def test_uniform_higher_entropy_than_constant(self, model):
        r_uni = model.compute({"text_tokens": ["a", "b", "c", "d"]})
        r_con = model.compute({"text_tokens": ["a", "a", "a", "a"]})
        assert r_uni["entropy"] > r_con["entropy"]

    def test_compression_ratio_range(self, model):
        result = model.compute({"text_tokens": ["a", "b", "a", "c"]})
        assert 0.0 < result["compression_ratio"] <= 1.0

    def test_all_unique_compression_ratio_1(self, model):
        result = model.compute({"text_tokens": ["a", "b", "c", "d"]})
        assert abs(result["compression_ratio"] - 1.0) < 1e-9

    def test_balagha_score_non_negative(self, model):
        result = model.compute({"text_tokens": ["in", "the", "name", "of", "God"]})
        assert result["balagha_score"] >= 0.0

    def test_mutual_info_non_negative(self, model):
        result = model.compute({"text_tokens": ["a", "b", "a", "b", "a"]})
        assert result["mutual_info"] >= 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_single_token_fallback(self, model):
        result = model.compute({"text_tokens": ["bismillah"]})
        assert result["entropy"] == 0.0
