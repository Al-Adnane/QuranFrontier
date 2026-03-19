#!/usr/bin/env python3
"""Tests for AsbabIkmalDinCompletion (QSM-746)."""
import pytest
from science.asbab_ikmal_din_completion.asbab_ikmal_din_completion import (
    AsbabIkmalDinCompletion,
)


class TestAsbabIkmalDinCompletion:

    @pytest.fixture
    def model(self):
        return AsbabIkmalDinCompletion()

    def test_initialization(self, model):
        assert model.model_id == "QSM-746"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "المائدة" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"day": "arafah", "year_hijri": 10})
        for key in ("deen_complete", "completion_date", "post_completion_additions", "seal_index"):
            assert key in result

    def test_complete_on_arafah_year_10(self, model):
        result = model.compute({"day": "arafah", "year_hijri": 10})
        assert result["deen_complete"] is True

    def test_seal_index_one_at_completion(self, model):
        result = model.compute({"day": "arafah", "year_hijri": 10})
        assert result["seal_index"] == 1.0

    def test_no_post_completion_additions(self, model):
        result = model.compute({"day": "arafah", "year_hijri": 10})
        assert result["post_completion_additions"] is False

    def test_incomplete_on_other_day(self, model):
        result = model.compute({"day": "monday", "year_hijri": 10})
        assert result["deen_complete"] is False

    def test_incomplete_wrong_year(self, model):
        result = model.compute({"day": "arafah", "year_hijri": 5})
        assert result["deen_complete"] is False

    def test_completion_date_string(self, model):
        result = model.compute({"day": "arafah", "year_hijri": 10})
        assert isinstance(result["completion_date"], str)
        assert "10 AH" in result["completion_date"]

    def test_seal_index_partial_before_completion(self, model):
        result = model.compute({"day": "monday", "year_hijri": 5})
        assert 0.0 < result["seal_index"] < 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True
