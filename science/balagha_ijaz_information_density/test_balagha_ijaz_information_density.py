#!/usr/bin/env python3
"""Tests for BalaghaIjazInformationDensity (QSM-795)."""
import pytest
from science.balagha_ijaz_information_density.balagha_ijaz_information_density import (
    BalaghaIjazInformationDensity,
)


class TestBalaghaIjazInformationDensity:

    @pytest.fixture
    def model(self):
        return BalaghaIjazInformationDensity()

    def test_initialization(self, model):
        assert model.model_id == "QSM-795"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الإيجاز" in model.islamic_source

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
        result = model.compute({"words": 3, "meanings": 7})
        for key in ("density", "compression_type", "recoverability", "miracle_index"):
            assert key in result

    def test_density_calculation(self, model):
        result = model.compute({"words": 2, "meanings": 6})
        assert abs(result["density"] - 3.0) < 1e-6

    def test_hadhf_with_deleted_element(self, model):
        result = model.compute({"deleted_element": "the subject"})
        assert result["compression_type"] == "hadhf"

    def test_qasr_without_deleted_element(self, model):
        result = model.compute({"deleted_element": ""})
        assert result["compression_type"] == "qasr"

    def test_recoverability_true(self, model):
        result = model.compute({"recovery_possible": True})
        assert result["recoverability"] == 1.0

    def test_recoverability_false(self, model):
        result = model.compute({"recovery_possible": False})
        assert result["recoverability"] == 0.5

    def test_miracle_index_equals_density_times_recoverability(self, model):
        result = model.compute({"words": 4, "meanings": 8, "recovery_possible": True})
        assert abs(result["miracle_index"] - result["density"] * result["recoverability"]) < 1e-6

    def test_miracle_index_positive(self, model):
        result = model.compute({"words": 3, "meanings": 7})
        assert result["miracle_index"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
