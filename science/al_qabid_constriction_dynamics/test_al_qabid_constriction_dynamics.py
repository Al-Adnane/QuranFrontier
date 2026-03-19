#!/usr/bin/env python3
"""Tests for AlQabidConstrictionDynamics (QSM-589)."""
import math
import pytest
from science.al_qabid_constriction_dynamics.al_qabid_constriction_dynamics import AlQabidConstrictionDynamics


class TestAlQabidConstrictionDynamics:

    @pytest.fixture
    def model(self):
        return AlQabidConstrictionDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-589"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("lambda" in s.lower() or "contraction" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"lambda_val": 0.5, "x0": 1.0, "n_steps": 5})
        for key in ("lambda_val", "x_final", "fixed_point", "is_contraction", "error"):
            assert key in result

    def test_contraction_flag_true(self, model):
        result = model.compute({"lambda_val": 0.5})
        assert result["is_contraction"] is True

    def test_expansion_flag_false(self, model):
        result = model.compute({"lambda_val": 2.0})
        assert result["is_contraction"] is False

    def test_convergence_to_fixed_point(self, model):
        result = model.compute({"lambda_val": 0.1, "x0": 100.0, "n_steps": 30})
        assert result["error"] < 1e-20

    def test_convergence_rate_positive(self, model):
        result = model.compute({"lambda_val": 0.5})
        assert result["convergence_rate"] > 0

    def test_fixed_point_is_zero(self, model):
        result = model.compute({})
        assert result["fixed_point"] == 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
