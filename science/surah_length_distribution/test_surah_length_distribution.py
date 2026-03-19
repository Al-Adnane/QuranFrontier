#!/usr/bin/env python3
"""Tests for SurahLengthDistribution (QSM-513)."""
import math
import pytest
from science.surah_length_distribution.surah_length_distribution import SurahLengthDistribution


class TestSurahLengthDistribution:

    @pytest.fixture
    def model(self):
        return SurahLengthDistribution()

    # Initialisation
    def test_model_id(self, model):
        assert model.model_id == "QSM-513"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_name_framework(self, model):
        assert model.name is not None
        assert model.framework is not None

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    # Canonical data
    def test_surah_count_114(self, model):
        assert len(model.SURAH_VERSE_COUNTS) == 114

    def test_longest_surah_286(self, model):
        assert max(model.SURAH_VERSE_COUNTS) == 286

    def test_all_counts_positive(self, model):
        assert all(v > 0 for v in model.SURAH_VERSE_COUNTS)

    # Descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("log" in s.lower() or "μ" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 4
        assert any("μ̂" in e or "MLE" in e.upper() or "mu" in e.lower() for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("num_surahs", "mu_hat", "sigma_hat", "lognormal_mean",
                    "lognormal_median", "ks_statistic", "descriptive",
                    "longest_surah", "shortest_surah", "surahs_under_50"):
            assert key in result, f"Missing key: {key}"

    def test_num_surahs_114(self, model):
        result = model.compute({})
        assert result["num_surahs"] == 114

    def test_longest_surah_result(self, model):
        result = model.compute({})
        assert result["longest_surah"] == 286

    def test_sigma_hat_positive(self, model):
        result = model.compute({})
        assert result["sigma_hat"] > 0

    def test_mu_hat_finite(self, model):
        result = model.compute({})
        assert math.isfinite(result["mu_hat"])

    def test_ks_statistic_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["ks_statistic"] <= 1.0

    def test_lognormal_mean_gt_median(self, model):
        result = model.compute({})
        assert result["lognormal_mean"] >= result["lognormal_median"]

    def test_descriptive_keys(self, model):
        result = model.compute({})
        for key in ("mean", "std", "median", "min", "max"):
            assert key in result["descriptive"], f"Missing descriptive key: {key}"

    def test_surahs_under_50_count(self, model):
        result = model.compute({})
        assert result["surahs_under_50"] > 0

    def test_custom_verse_counts(self, model):
        custom = [7, 286, 50, 30, 20, 10, 5, 3, 100, 60]
        result = model.compute({"verse_counts": custom})
        assert result["num_surahs"] == len(custom)
        assert result["longest_surah"] == 286

    def test_descriptive_mean_positive(self, model):
        result = model.compute({})
        assert result["descriptive"]["mean"] > 0

    # verify()
    def test_verify_valid(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-513"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 6
