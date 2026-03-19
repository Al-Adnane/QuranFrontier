#!/usr/bin/env python3
"""Tests for IltifatNaturalTransformation (QSM-225)."""
import math
import pytest
from science.iltifat_natural_transformation.iltifat_natural_transformation import IltifatNaturalTransformation


class TestIltifatNaturalTransformation:

    @pytest.fixture
    def model(self):
        return IltifatNaturalTransformation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-225"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "iltifat" in model.islamic_source.lower()

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("functor" in s.lower() or "natural" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"discourse_sequence": ["I", "you", "he"]})
        for key in ("n_shifts", "shift_types", "functor_composition",
                    "naturality_measure", "iltifat_score"):
            assert key in result

    def test_no_shifts_same_person(self, model):
        result = model.compute({"discourse_sequence": ["I", "I", "I"]})
        assert result["n_shifts"] == 0

    def test_shifts_counted_correctly(self, model):
        result = model.compute({"discourse_sequence": ["I", "you", "he"]})
        assert result["n_shifts"] == 2

    def test_iltifat_score_range(self, model):
        result = model.compute({"discourse_sequence": ["I", "we", "you", "he", "they"]})
        assert 0.0 <= result["iltifat_score"] < 1.0

    def test_naturality_measure_range(self, model):
        result = model.compute({"discourse_sequence": ["I", "you", "I"]})
        assert 0.0 <= result["naturality_measure"] <= 1.0

    def test_shift_types_dict(self, model):
        result = model.compute({"discourse_sequence": ["I", "you"]})
        assert isinstance(result["shift_types"], dict)
        assert len(result["shift_types"]) > 0

    def test_alternating_max_shifts(self, model):
        result = model.compute({"discourse_sequence": ["I", "you", "I", "you", "I"]})
        assert result["n_shifts"] >= 4

    def test_functor_composition_non_negative(self, model):
        result = model.compute({"discourse_sequence": ["I", "you", "he"]})
        assert result["functor_composition"] >= 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
