#!/usr/bin/env python3
"""Tests for AlBasitDilationOperator (QSM-590)."""
import pytest
from science.al_basit_dilation_operator.al_basit_dilation_operator import AlBasitDilationOperator


class TestAlBasitDilationOperator:

    @pytest.fixture
    def model(self):
        return AlBasitDilationOperator()

    def test_initialization(self, model):
        assert model.model_id == "QSM-590"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("lambda" in s.lower() or "dilation" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"lambda_basit": 2.0, "lambda_qabid": 0.5})
        for key in ("lambda_basit", "x_final", "is_dilation", "inverse_pair_err"):
            assert key in result

    def test_dilation_flag_true(self, model):
        result = model.compute({"lambda_basit": 2.0})
        assert result["is_dilation"] is True

    def test_dilation_flag_false(self, model):
        result = model.compute({"lambda_basit": 0.5})
        assert result["is_dilation"] is False

    def test_inverse_pair_identity(self, model):
        result = model.compute({"lambda_basit": 2.0, "lambda_qabid": 0.5})
        assert result["inverse_pair_err"] < 1e-10

    def test_expansion_ratio_greater_than_one(self, model):
        result = model.compute({"lambda_basit": 2.0, "x0": 1.0, "n_steps": 3})
        assert result["expansion_ratio"] > 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
