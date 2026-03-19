#!/usr/bin/env python3
"""Tests for AlJabbarRestoringForce (QSM-581)."""
import math
import pytest
from science.al_jabbar_restoring_force.al_jabbar_restoring_force import AlJabbarRestoringForce


class TestAlJabbarRestoringForce:

    @pytest.fixture
    def model(self):
        return AlJabbarRestoringForce()

    def test_initialization(self, model):
        assert model.model_id == "QSM-581"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("F_jabr" in s or "Restoring" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("restoring_force", "potential_energy", "omega", "x_at_t", "is_restored"):
            assert key in result

    def test_restoring_force_formula(self, model):
        result = model.compute({"x": 3.0, "x_eq": 1.0, "k": 2.0})
        assert abs(result["restoring_force"] - (-4.0)) < 1e-9

    def test_force_zero_at_eq(self, model):
        result = model.compute({"x": 0.0, "x_eq": 0.0, "k": 1.0})
        assert abs(result["restoring_force"]) < 1e-12

    def test_potential_positive(self, model):
        result = model.compute({"x": 2.0, "x_eq": 0.0, "k": 1.0})
        assert result["potential_energy"] > 0

    def test_potential_formula(self, model):
        result = model.compute({"x": 2.0, "x_eq": 0.0, "k": 4.0})
        assert abs(result["potential_energy"] - 8.0) < 1e-9

    def test_omega_formula(self, model):
        result = model.compute({"k": 4.0, "mass": 1.0})
        assert abs(result["omega"] - 2.0) < 1e-9

    def test_is_restored_at_eq(self, model):
        result = model.compute({"x": 0.05, "x_eq": 0.0})
        assert result["is_restored"] is True

    def test_not_restored_far(self, model):
        result = model.compute({"x": 5.0, "x_eq": 0.0})
        assert result["is_restored"] is False

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
