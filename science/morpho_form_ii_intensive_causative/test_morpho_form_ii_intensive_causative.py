#!/usr/bin/env python3
"""Tests for MorphoFormIIIntensiveCausative (QSM-761)."""
import pytest
from science.morpho_form_ii_intensive_causative.morpho_form_ii_intensive_causative import (
    MorphoFormIIIntensiveCausative,
)


class TestMorphoFormIIIntensiveCausative:

    @pytest.fixture
    def model(self):
        return MorphoFormIIIntensiveCausative()

    def test_initialization(self, model):
        assert model.model_id == "QSM-761"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"form_i_meaning": "write", "object": "book", "intensity": 5.0})
        for key in ("form_ii_meaning", "causativity", "iteration_count", "semantic_shift"):
            assert key in result

    def test_causativity_always_true(self, model):
        for intensity in (1.0, 5.0, 10.0):
            result = model.compute({"form_i_meaning": "learn", "object": "x", "intensity": intensity})
            assert result["causativity"] is True

    def test_iteration_count_equals_intensity(self, model):
        result = model.compute({"form_i_meaning": "say", "object": "word", "intensity": 7.0})
        assert result["iteration_count"] == 7.0

    def test_high_intensity_iterative(self, model):
        result = model.compute({"form_i_meaning": "hit", "object": "drum", "intensity": 5.0})
        assert result["semantic_shift"] == "simple→iterative"

    def test_low_intensity_causative(self, model):
        result = model.compute({"form_i_meaning": "go", "object": "child", "intensity": 1.5})
        assert result["semantic_shift"] == "intrans→causative"

    def test_intensity_clamped(self, model):
        result = model.compute({"form_i_meaning": "run", "object": "x", "intensity": 100.0})
        assert result["iteration_count"] == 10.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0
