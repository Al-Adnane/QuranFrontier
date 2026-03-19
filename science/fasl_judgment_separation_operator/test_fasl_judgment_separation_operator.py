#!/usr/bin/env python3
"""Tests for FaslJudgmentSeparationOperator (QSM-543)."""
import math
import pytest
from science.fasl_judgment_separation_operator.fasl_judgment_separation_operator import (
    FaslJudgmentSeparationOperator,
)


class TestFaslJudgmentSeparationOperator:

    @pytest.fixture
    def model(self):
        return FaslJudgmentSeparationOperator()

    def test_initialization(self, model):
        assert model.model_id == "QSM-543"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures_count(self, model):
        assert len(model.get_mathematical_structures()) >= 3

    def test_key_equations_count(self, model):
        assert len(model.get_key_equations()) >= 2

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("p_righteous", "p_sinful", "idempotent_ok", "completeness_ok"):
            assert key in result

    def test_probabilities_sum_to_one(self, model):
        result = model.compute({"alpha": 0.6, "beta": 0.8})
        assert abs(result["p_righteous"] + result["p_sinful"] - 1.0) < 1e-9

    def test_completeness_ok(self, model):
        result = model.compute({"alpha": 0.5, "beta": 0.5})
        assert result["completeness_ok"] is True

    def test_idempotent_ok(self, model):
        result = model.compute({})
        assert result["idempotent_ok"] is True

    def test_pure_righteous(self, model):
        result = model.compute({"alpha": 1.0, "beta": 0.0})
        assert abs(result["p_righteous"] - 1.0) < 1e-9
        assert abs(result["p_sinful"]) < 1e-9

    def test_pure_sinful(self, model):
        result = model.compute({"alpha": 0.0, "beta": 1.0})
        assert abs(result["p_righteous"]) < 1e-9
        assert abs(result["p_sinful"] - 1.0) < 1e-9

    def test_probabilities_nonneg(self, model):
        result = model.compute({"alpha": 0.3, "beta": 0.7})
        assert result["p_righteous"] >= 0
        assert result["p_sinful"] >= 0

    def test_projection_norm_range(self, model):
        result = model.compute({"alpha": 0.6, "beta": 0.8})
        assert 0.0 <= result["projection_norm"] <= 1.0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["completeness_ok"] is True

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-543"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
