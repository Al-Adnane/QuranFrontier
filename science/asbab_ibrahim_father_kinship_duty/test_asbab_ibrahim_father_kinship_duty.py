#!/usr/bin/env python3
"""Tests for AsbabIbrahimFatherKinshipDuty (QSM-754)."""
import pytest
from science.asbab_ibrahim_father_kinship_duty.asbab_ibrahim_father_kinship_duty import (
    AsbabIbrahimFatherKinshipDuty,
)


class TestAsbabIbrahimFatherKinshipDuty:

    @pytest.fixture
    def model(self):
        return AsbabIbrahimFatherKinshipDuty()

    def test_initialization(self, model):
        assert model.model_id == "QSM-754"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "التوبة" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"kinship_degree": 1, "deceased_iman": False})
        for key in ("intercession_permitted", "utility_kinship", "utility_religious", "dominant_value"):
            assert key in result

    def test_no_iman_no_intercession(self, model):
        result = model.compute({"kinship_degree": 1, "deceased_iman": False})
        assert result["intercession_permitted"] is False

    def test_with_iman_intercession_permitted(self, model):
        result = model.compute({"kinship_degree": 1, "deceased_iman": True})
        assert result["intercession_permitted"] is True

    def test_religious_boundary_dominates_without_iman(self, model):
        result = model.compute({"deceased_iman": False})
        assert result["dominant_value"] == "religious_boundary"

    def test_utility_kinship_closer_greater(self, model):
        r1 = model.compute({"kinship_degree": 1, "deceased_iman": False})
        r2 = model.compute({"kinship_degree": 2, "deceased_iman": False})
        assert r1["utility_kinship"] > r2["utility_kinship"]

    def test_utility_religious_zero_without_iman(self, model):
        result = model.compute({"deceased_iman": False})
        assert result["utility_religious"] == 0.0

    def test_utility_religious_one_with_iman(self, model):
        result = model.compute({"deceased_iman": True})
        assert result["utility_religious"] == 1.0

    def test_dominant_value_both_with_iman(self, model):
        result = model.compute({"deceased_iman": True})
        assert result["dominant_value"] == "kinship_and_faith"

    def test_verify(self, model):
        assert model.verify()["valid"] is True
