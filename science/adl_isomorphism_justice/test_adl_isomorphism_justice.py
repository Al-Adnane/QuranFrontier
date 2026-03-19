#!/usr/bin/env python3
"""Tests for AdlIsomorphismJustice (QSM-669)."""
import pytest
from science.adl_isomorphism_justice.adl_isomorphism_justice import AdlIsomorphismJustice


class TestAdlIsomorphismJustice:

    @pytest.fixture
    def model(self):
        return AdlIsomorphismJustice()

    def test_initialization(self, model):
        assert model.model_id == "QSM-669"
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
        for key in ("justice_index", "imbalance", "is_isomorphism"):
            assert key in result

    def test_perfect_justice(self, model):
        result = model.compute({"rights": [1.0, 0.8], "duties": [1.0, 0.8]})
        assert result["is_isomorphism"] is True
        assert abs(result["justice_index"] - 1.0) < 1e-9

    def test_mismatch_reduces_justice(self, model):
        result = model.compute({"rights": [1.0, 1.0], "duties": [0.5, 0.5]})
        assert result["justice_index"] < 1.0

    def test_justice_index_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["justice_index"] <= 1.0

    def test_kernel_size(self, model):
        result = model.compute({"rights": [1.0, 1.0], "duties": [1.0, 0.0]})
        assert result["kernel_size"] == 1

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
