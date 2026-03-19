#!/usr/bin/env python3
"""Tests for RootKhlqCreationOperator (QSM-900)."""
import math
import pytest
from science.root_khlq_creation_operator.root_khlq_creation_operator import RootKhlqCreationOperator


class TestRootKhlqCreationOperator:

    @pytest.fixture
    def model(self):
        return RootKhlqCreationOperator()

    def test_initialization(self, model):
        assert model.model_id == "QSM-900"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"input_state": "void", "creation_type": "ex_nihilo"})
        for key in ("output_entity", "creation_mode", "energy_required", "khalq_count"):
            assert key in result

    def test_ex_nihilo_infinite_energy(self, model):
        result = model.compute({"input_state": "void", "creation_type": "ex_nihilo"})
        assert result["energy_required"] == float('inf')
        assert result["creation_mode"] == "divine_ex_nihilo"

    def test_from_matter_finite_energy(self, model):
        result = model.compute({"input_state": "clay", "creation_type": "from_matter"})
        assert math.isfinite(result["energy_required"])
        assert result["energy_required"] > 0

    def test_transformation(self, model):
        result = model.compute({"input_state": "water", "creation_type": "transformation"})
        assert result["creation_mode"] == "state_transformation"
        assert result["energy_required"] < 100.0

    def test_khalq_count(self, model):
        result = model.compute({})
        assert result["khalq_count"] == 251

    def test_invalid_creation_type_defaults(self, model):
        result = model.compute({"creation_type": "invalid"})
        assert result["creation_mode"] == "material_creation"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "خ-ل-ق" in model.islamic_source
