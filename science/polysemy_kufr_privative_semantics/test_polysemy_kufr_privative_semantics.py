#!/usr/bin/env python3
"""Tests for PolysemyKufrPrivativeSemantics (QSM-737)."""
import pytest
from science.polysemy_kufr_privative_semantics.polysemy_kufr_privative_semantics import (
    PolysemyKufrPrivativeSemantics,
)


class TestPolysemyKufrPrivativeSemantics:

    @pytest.fixture
    def model(self):
        return PolysemyKufrPrivativeSemantics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-737"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "الزمر" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("privat" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"context": "theological"})
        for key in ("kufr_sense", "privative_reading", "semantic_field", "coverage_index"):
            assert key in result

    def test_theological_is_privative(self, model):
        result = model.compute({"context": "theological"})
        assert result["privative_reading"] is True

    def test_agricultural_not_privative(self, model):
        result = model.compute({"context": "agricultural"})
        assert result["privative_reading"] is False

    def test_agricultural_full_coverage(self, model):
        result = model.compute({"context": "agricultural"})
        assert result["coverage_index"] == 1.0

    def test_theological_zero_coverage(self, model):
        result = model.compute({"context": "theological"})
        assert result["coverage_index"] == 0.0

    def test_social_privative(self, model):
        result = model.compute({"context": "social"})
        assert result["privative_reading"] is True

    def test_seeds_object_overrides(self, model):
        result = model.compute({"context": "theological", "object": "seeds"})
        assert result["kufr_sense"] == "covering_seeds"

    def test_kufr_sense_is_string(self, model):
        result = model.compute({"context": "theological"})
        assert isinstance(result["kufr_sense"], str)

    def test_semantic_field_is_string(self, model):
        result = model.compute({"context": "theological"})
        assert isinstance(result["semantic_field"], str)

    def test_coverage_index_range(self, model):
        for ctx in ["theological", "agricultural", "social"]:
            result = model.compute({"context": ctx})
            assert 0.0 <= result["coverage_index"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
