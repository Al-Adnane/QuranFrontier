#!/usr/bin/env python3
"""Tests for AlQayyumSelfSustaining (QSM-608)."""
import pytest
from science.al_qayyum_self_sustaining.al_qayyum_self_sustaining import AlQayyumSelfSustaining


class TestAlQayyumSelfSustaining:

    @pytest.fixture
    def model(self):
        return AlQayyumSelfSustaining()

    def test_initialization(self, model):
        assert model.model_id == "QSM-608"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("fixed point" in s.lower() or "Fixed point" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"S0": 0.1, "r": 1.5})
        for key in ("final_state", "fixed_point", "convergence_error", "converged", "iterations"):
            assert key in result

    def test_convergence(self, model):
        result = model.compute({"S0": 0.1, "r": 2.0, "dt": 0.05, "steps": 300})
        assert result["converged"] is True

    def test_final_state_in_range(self, model):
        result = model.compute({"S0": 0.5, "r": 1.5})
        assert 0.0 <= result["final_state"] <= 1.0

    def test_convergence_error_nonnegative(self, model):
        result = model.compute({})
        assert result["convergence_error"] >= 0.0

    def test_fixed_point_is_one(self, model):
        result = model.compute({})
        assert result["fixed_point"] == 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
