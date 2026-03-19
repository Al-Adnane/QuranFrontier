#!/usr/bin/env python3
"""Tests for AlWaqiahThreeGroups (QSM-356)."""
import pytest
from science.al_waqiah_three_groups.al_waqiah_three_groups import AlWaqiahThreeGroups


class TestAlWaqiahThreeGroups:

    @pytest.fixture
    def model(self):
        return AlWaqiahThreeGroups()

    def test_initialization(self, model):
        assert model.model_id == "QSM-356"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"scores": [0.1, 0.5, 0.9, 1.0, 0.3, 0.7]})
        for key in ("foremost", "right_hand", "left_hand", "distribution", "waqiah_score"):
            assert key in result

    def test_foremost_has_highest_scores(self, model):
        scores = list(range(1, 21))
        result = model.compute({"scores": scores})
        if result["foremost"] and result["left_hand"]:
            assert min(result["foremost"]) >= max(result["left_hand"])

    def test_distribution_sums_to_one(self, model):
        result = model.compute({"scores": [0.1, 0.4, 0.6, 0.8, 1.0]})
        total = sum(result["distribution"].values())
        assert abs(total - 1.0) < 1e-9

    def test_waqiah_score_range(self, model):
        result = model.compute({"scores": [float(i) for i in range(10)]})
        assert -1.0 < result["waqiah_score"] < 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-356"
