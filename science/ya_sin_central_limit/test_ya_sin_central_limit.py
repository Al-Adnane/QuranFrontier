#!/usr/bin/env python3
"""Tests for YaSinCentralLimit (QSM-336)."""
import pytest
from science.ya_sin_central_limit.ya_sin_central_limit import YaSinCentralLimit


class TestYaSinCentralLimit:

    @pytest.fixture
    def model(self):
        return YaSinCentralLimit()

    def test_initialization(self, model):
        assert model.model_id == "QSM-336"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("X̄" in e or "CLT" in e or "N(μ" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("sample_means", "mean_of_means", "std_of_means", "normality_score", "ya_sin_score"):
            assert key in result

    def test_sample_means_length(self, model):
        result = model.compute({"n_samples": 100, "sample_size": 10, "seed": 0})
        assert len(result["sample_means"]) == 100

    def test_normality_score_range(self, model):
        result = model.compute({"n_samples": 200, "sample_size": 30, "seed": 1})
        assert 0.0 <= result["normality_score"] <= 1.0

    def test_std_of_means_non_negative(self, model):
        result = model.compute({})
        assert result["std_of_means"] >= 0.0

    def test_larger_sample_size_better_normality(self, model):
        r_small = model.compute({"sample_size": 2, "n_samples": 200, "seed": 5})
        r_large = model.compute({"sample_size": 100, "n_samples": 200, "seed": 5})
        # Larger sample size generally gives better normality
        assert r_large["normality_score"] >= r_small["normality_score"] - 0.1

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_ya_sin_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["ya_sin_score"] <= 1.0
