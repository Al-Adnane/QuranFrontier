#!/usr/bin/env python3
"""Tests for TajalliHodgeDecomposition (QSM-213)."""
import math
import pytest
from research.science.unclassified.tajalli_hodge_decomposition.tajalli_hodge_decomposition import TajalliHodgeDecomposition


class TestTajalliHodgeDecomposition:

    @pytest.fixture
    def model(self):
        return TajalliHodgeDecomposition()

    def test_initialization(self, model):
        assert model.model_id == "QSM-213"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Hodge" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("dα" in eq or "hodge" in eq.lower() or "Hodge" in eq for eq in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"vector_field": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]})
        for key in ("harmonic_component", "exact_component", "coexact_component",
                    "hodge_number", "tajalli_score"):
            assert key in result

    def test_tajalli_score_range(self, model):
        result = model.compute({"vector_field": [[1.0, 2.0, 0.5], [0.5, 1.0, 2.0]]})
        assert 0.0 <= result["tajalli_score"] <= 1.0

    def test_norms_nonneg(self, model):
        result = model.compute({"vector_field": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]})
        assert result["harmonic_component"] >= 0.0
        assert result["exact_component"] >= 0.0
        assert result["coexact_component"] >= 0.0

    def test_uniform_field_high_harmonic(self, model):
        result = model.compute({"vector_field": [[1.0, 0.0, 0.0]] * 5})
        assert result["harmonic_component"] > 0.5

    def test_hodge_number_type(self, model):
        result = model.compute({})
        assert isinstance(result["hodge_number"], int)

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["tajalli_score"] >= 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)

    def test_islamic_source(self, model):
        assert "tajalli" in model.islamic_source.lower() or "Ibn Arabi" in model.islamic_source
