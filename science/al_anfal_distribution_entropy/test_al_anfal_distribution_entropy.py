#!/usr/bin/env python3
"""Tests for AlAnfalDistributionEntropy (QSM-308)."""
import math
import pytest
from science.al_anfal_distribution_entropy.al_anfal_distribution_entropy import AlAnfalDistributionEntropy


class TestAlAnfalDistributionEntropy:

    @pytest.fixture
    def model(self):
        return AlAnfalDistributionEntropy()

    def test_initialization(self, model):
        assert model.model_id == "QSM-308"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("entropy" in s.lower() or "H(p)" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"total": 100.0, "n_fighters": 10, "khums_fraction": 0.2})
        for key in ("khums", "fighter_share", "entropy", "gini", "anfal_score"):
            assert key in result

    def test_khums_amount(self, model):
        result = model.compute({"total": 100.0, "n_fighters": 10, "khums_fraction": 0.2})
        assert abs(result["khums"] - 20.0) < 1e-9

    def test_fighter_share(self, model):
        result = model.compute({"total": 100.0, "n_fighters": 10, "khums_fraction": 0.2})
        assert abs(result["fighter_share"] - 8.0) < 1e-9

    def test_entropy_positive(self, model):
        result = model.compute({"total": 100.0, "n_fighters": 5})
        assert result["entropy"] > 0

    def test_gini_range(self, model):
        result = model.compute({"total": 100.0, "n_fighters": 10})
        assert 0.0 <= result["gini"] <= 1.0

    def test_anfal_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["anfal_score"] <= 1.0

    def test_more_fighters_lower_share(self, model):
        r1 = model.compute({"total": 100.0, "n_fighters": 5})
        r2 = model.compute({"total": 100.0, "n_fighters": 20})
        assert r2["fighter_share"] < r1["fighter_share"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-308"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_khums_full_zero_fighters(self, model):
        result = model.compute({"total": 100.0, "n_fighters": 1, "khums_fraction": 1.0})
        assert abs(result["khums"] - 100.0) < 1e-9
        assert abs(result["fighter_share"] - 0.0) < 1e-9
