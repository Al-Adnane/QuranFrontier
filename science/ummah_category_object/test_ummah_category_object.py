#!/usr/bin/env python3
"""Tests for UmmahCategoryObject (QSM-668)."""
import pytest
from science.ummah_category_object.ummah_category_object import UmmahCategoryObject


class TestUmmahCategoryObject:

    @pytest.fixture
    def model(self):
        return UmmahCategoryObject()

    def test_initialization(self, model):
        assert model.model_id == "QSM-668"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("cohesion", "mean_brotherhood", "community_strength"):
            assert key in result

    def test_full_cohesion(self, model):
        result = model.compute({"n_objects": 3,
                                "bond_matrix": [[1.0, 0.8, 0.7],
                                                [0.8, 1.0, 0.9],
                                                [0.7, 0.9, 1.0]]})
        assert abs(result["cohesion"] - 1.0) < 1e-9

    def test_isolated_zero_cohesion(self, model):
        result = model.compute({"n_objects": 3,
                                "bond_matrix": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]})
        assert result["cohesion"] == 0.0

    def test_community_strength_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["community_strength"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
