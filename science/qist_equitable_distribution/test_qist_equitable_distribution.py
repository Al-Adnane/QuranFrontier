#!/usr/bin/env python3
"""Tests for QistEquitableDistribution (QSM-559)."""
import pytest
from science.qist_equitable_distribution.qist_equitable_distribution import QistEquitableDistribution


class TestQistEquitableDistribution:

    @pytest.fixture
    def model(self):
        return QistEquitableDistribution()

    def test_initialization(self, model):
        assert model.model_id == "QSM-559"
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
        for k in ("wasserstein_1", "gini_actual", "gini_just",
                  "qist_score", "is_perfect"):
            assert k in r

    def test_perfect_qist_w1_zero(self, model):
        r = model.compute({"actual": [1.0, 1.0, 1.0], "just": [1.0, 1.0, 1.0]})
        assert r["is_perfect"] is True

    def test_perfect_qist_score(self, model):
        r = model.compute({"actual": [1.0, 1.0], "just": [1.0, 1.0]})
        assert abs(r["qist_score"] - 1.0) < 1e-9

    def test_unequal_w1_positive(self, model):
        r = model.compute({"actual": [10.0, 90.0], "just": [50.0, 50.0]})
        assert r["wasserstein_1"] > 0

    def test_gini_range(self, model):
        r = model.compute({"actual": [10.0, 20.0, 30.0, 40.0]})
        assert 0.0 <= r["gini_actual"] <= 1.0

    def test_qist_score_range(self, model):
        r = model.compute({})
        assert 0.0 < r["qist_score"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
