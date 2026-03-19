#!/usr/bin/env python3
"""Tests for UnsIntimacyNoncommutative (QSM-218)."""
import math
import pytest
from science.uns_intimacy_noncommutative.uns_intimacy_noncommutative import UnsIntimacyNoncommutative


class TestUnsIntimacyNoncommutative:

    @pytest.fixture
    def model(self):
        return UnsIntimacyNoncommutative()

    def test_initialization(self, model):
        assert model.model_id == "QSM-218"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("commutator" in s.lower() or "[A, B]" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("[A, B]" in eq for eq in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("commutator_norm", "anti_commutator_norm", "intimacy_measure",
                    "noncommutativity", "uns_score"):
            assert key in result

    def test_commuting_matrices_zero_commutator(self, model):
        I = [[1.0, 0.0], [0.0, 1.0]]
        result = model.compute({"matrix_a": I, "matrix_b": I})
        assert result["commutator_norm"] < 1e-9

    def test_commuting_matrices_intimacy_one(self, model):
        I = [[1.0, 0.0], [0.0, 1.0]]
        result = model.compute({"matrix_a": I, "matrix_b": I})
        assert abs(result["intimacy_measure"] - 1.0) < 1e-9

    def test_uns_score_range(self, model):
        result = model.compute({})
        assert 0.0 < result["uns_score"] < 1.0

    def test_noncommuting_lower_intimacy(self, model):
        # Non-commuting: upper and lower triangular matrices
        A = [[1.0, 1.0], [0.0, 1.0]]
        B = [[1.0, 0.0], [1.0, 1.0]]
        I = [[1.0, 0.0], [0.0, 1.0]]
        r_noncommute = model.compute({"matrix_a": A, "matrix_b": B})
        r_commute = model.compute({"matrix_a": I, "matrix_b": I})
        assert r_noncommute["intimacy_measure"] < r_commute["intimacy_measure"]

    def test_commutator_norm_nonneg(self, model):
        result = model.compute({})
        assert result["commutator_norm"] >= 0.0

    def test_noncommutativity_nonneg(self, model):
        result = model.compute({})
        assert result["noncommutativity"] >= 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)

    def test_islamic_source(self, model):
        assert "uns" in model.islamic_source.lower() or "intimacy" in model.islamic_source.lower()
