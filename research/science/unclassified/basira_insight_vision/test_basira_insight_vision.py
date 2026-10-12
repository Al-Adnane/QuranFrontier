#!/usr/bin/env python3
"""Tests for BasiraInsightVision (QSM-053)."""
import math
import pytest
from research.science.unclassified.basira_insight_vision.basira_insight_vision import BasiraInsightVision


class TestBasiraInsightVision:

    @pytest.fixture
    def model(self):
        return BasiraInsightVision()

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-053"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Fisher" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"observations": [1.0, 2.0, 3.0], "prior_variance": 1.0})
        for key in ("fisher_info", "posterior_clarity", "basira_score"):
            assert key in result

    def test_fisher_info_positive(self, model):
        result = model.compute({"observations": [1.0, 2.0, 3.0, 4.0], "prior_variance": 1.0})
        assert result["fisher_info"] > 0

    def test_basira_score_range(self, model):
        result = model.compute({"observations": [1.0, 2.0, 3.0], "prior_variance": 1.0})
        assert 0.0 <= result["basira_score"] < 1.0

    def test_posterior_clarity_range(self, model):
        result = model.compute({"observations": [1.0, 2.0, 3.0], "prior_variance": 1.0})
        assert 0.0 <= result["posterior_clarity"] <= 1.0

    def test_more_observations_increase_fisher(self, model):
        r_small = model.compute({"observations": [1.0, 2.0], "prior_variance": 1.0})
        r_large = model.compute({"observations": [1.0, 2.0, 3.0, 4.0, 5.0], "prior_variance": 1.0})
        assert r_large["fisher_info"] > r_small["fisher_info"]

    def test_lower_prior_variance_not_needed(self, model):
        # High prior uncertainty should yield valid output
        result = model.compute({"observations": [1.0, 2.0], "prior_variance": 100.0})
        assert result["basira_score"] >= 0

    def test_empty_observations_default(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_constant_observations(self, model):
        # Constant signal with very small likelihood variance → very high Fisher info
        result = model.compute({"observations": [5.0, 5.0, 5.0], "prior_variance": 1.0, "sigma_sq": 1e-9})
        assert result["fisher_info"] > 1e6

    # verify()
    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
