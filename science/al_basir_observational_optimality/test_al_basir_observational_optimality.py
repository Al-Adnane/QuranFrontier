#!/usr/bin/env python3
"""Tests for AlBasirObservationalOptimality (QSM-532)."""
import pytest
from science.al_basir_observational_optimality.al_basir_observational_optimality import (
    AlBasirObservationalOptimality,
)


class TestAlBasirObservationalOptimality:

    @pytest.fixture
    def model(self):
        return AlBasirObservationalOptimality()

    def test_initialization(self, model):
        assert model.model_id == "QSM-532"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures_count(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 3

    def test_key_equations_count(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 2

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"rho_diag": [0.6, 0.4], "povm_diag": [0.8, 0.2]})
        for key in ("probability", "complement_prob", "completeness_ok", "born_rule_valid"):
            assert key in result

    def test_born_rule_probability_range(self, model):
        result = model.compute({"rho_diag": [0.7, 0.3], "povm_diag": [0.9, 0.1]})
        assert 0.0 <= result["probability"] <= 1.0

    def test_completeness_relation(self, model):
        result = model.compute({"rho_diag": [0.5, 0.5], "povm_diag": [0.6, 0.4]})
        assert result["completeness_ok"] is True

    def test_probability_plus_complement_equals_one(self, model):
        result = model.compute({"rho_diag": [0.8, 0.2], "povm_diag": [0.7, 0.3]})
        total = result["probability"] + result["complement_prob"]
        assert abs(total - 1.0) < 1e-9

    def test_pure_state_zero_povm(self, model):
        result = model.compute({"rho_diag": [1.0, 0.0], "povm_diag": [0.0, 1.0]})
        assert abs(result["probability"]) < 1e-9

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["born_rule_valid"] is True

    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-532"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
