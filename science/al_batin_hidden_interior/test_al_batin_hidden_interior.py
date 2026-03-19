#!/usr/bin/env python3
"""Tests for AlBatinHiddenInterior (QSM-602)."""
import math
import pytest
from science.al_batin_hidden_interior.al_batin_hidden_interior import AlBatinHiddenInterior


class TestAlBatinHiddenInterior:

    @pytest.fixture
    def model(self):
        return AlBatinHiddenInterior()

    def test_initialization(self, model):
        assert model.model_id == "QSM-602"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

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
        result = model.compute({"radius": 1.0, "div_F": 1.0})
        for key in ("interior_area", "boundary_length", "interior_flux", "boundary_flux"):
            assert key in result

    def test_stokes_equality(self, model):
        result = model.compute({"radius": 2.0, "div_F": 3.0})
        assert abs(result["interior_flux"] - result["boundary_flux"]) < 1e-10

    def test_area_formula(self, model):
        result = model.compute({"radius": 2.0})
        assert abs(result["interior_area"] - math.pi * 4.0) < 1e-9

    def test_circumference_formula(self, model):
        result = model.compute({"radius": 3.0})
        assert abs(result["boundary_length"] - 2 * math.pi * 3.0) < 1e-9

    def test_isoperimetric_ratio_circle(self, model):
        result = model.compute({"radius": 5.0})
        assert abs(result["isoperimetric_ratio"] - 1.0) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
