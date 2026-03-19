#!/usr/bin/env python3
"""Tests for FitrahInnateSchema (QSM-695)."""
import pytest
from science.fitrah_innate_schema.fitrah_innate_schema import FitrahInnateSchema


class TestFitrahInnateSchema:

    @pytest.fixture
    def model(self):
        return FitrahInnateSchema()

    def test_initialization(self, model):
        assert model.model_id == "QSM-695"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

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
        for key in ("schema_activation", "posterior_moral", "moral_recognised", "fitrah_prior"):
            assert key in result

    def test_strong_evidence_high_posterior(self, model):
        result = model.compute({"likelihood": 0.95, "prior": 0.7})
        assert result["posterior_moral"] > 0.85

    def test_posterior_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["posterior_moral"] <= 1.0

    def test_fitrah_prior_default(self, model):
        result = model.compute({})
        assert abs(result["fitrah_prior"] - 0.7) < 1e-9

    def test_schema_activation_range(self, model):
        result = model.compute({"features": [0.5, 0.7, 0.8]})
        assert 0.0 <= result["schema_activation"] <= 1.0

    def test_moral_recognised_type(self, model):
        result = model.compute({})
        assert isinstance(result["moral_recognised"], bool)

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
