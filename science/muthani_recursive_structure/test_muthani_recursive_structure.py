#!/usr/bin/env python3
"""Tests for MuthaniRecursiveStructure (QSM-611)."""
import math
import pytest
from science.muthani_recursive_structure.muthani_recursive_structure import MuthaniRecursiveStructure


class TestMuthaniRecursiveStructure:

    @pytest.fixture
    def model(self):
        return MuthaniRecursiveStructure()

    def test_initialization(self, model):
        assert model.model_id == "QSM-611"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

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
        result = model.compute({})
        for key in ("string_length", "expected_length", "fractal_dimension", "iterations"):
            assert key in result

    def test_length_doubles(self, model):
        r1 = model.compute({"axiom": "G", "iterations": 3})
        r2 = model.compute({"axiom": "G", "iterations": 4})
        assert r2["string_length"] == 2 * r1["string_length"]

    def test_length_power_of_two(self, model):
        result = model.compute({"axiom": "G", "iterations": 5})
        assert result["string_length"] == 32

    def test_fractal_dimension_half_contraction(self, model):
        result = model.compute({"contraction": 0.5})
        assert abs(result["fractal_dimension"] - 1.0) < 1e-9

    def test_fractal_dimension_positive(self, model):
        result = model.compute({"contraction": 0.4})
        assert result["fractal_dimension"] > 0

    def test_string_preview_type(self, model):
        result = model.compute({})
        assert isinstance(result["string_preview"], str)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
