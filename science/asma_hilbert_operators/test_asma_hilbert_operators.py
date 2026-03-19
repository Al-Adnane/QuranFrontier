#!/usr/bin/env python3
"""Tests for AsmaHilbertOperators (QSM-235)."""
import math
import pytest
from science.asma_hilbert_operators.asma_hilbert_operators import AsmaHilbertOperators


class TestAsmaHilbertOperators:

    @pytest.fixture
    def model(self):
        return AsmaHilbertOperators()

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-235"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "7:180" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("spectral" in s.lower() or "eigenvalue" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 4

    # compute() contract
    def test_compute_default_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("eigenvalues", "spectral_radius", "trace",
                    "determinant", "asma_score"):
            assert key in result, f"Missing key: {key}"

    def test_trace_correct(self, model):
        M = [[3.0, 1.0], [1.0, 5.0]]
        result = model.compute({"operator_matrix": M})
        assert abs(result["trace"] - 8.0) < 1e-10

    def test_spectral_radius_nonneg(self, model):
        result = model.compute({})
        assert result["spectral_radius"] >= 0.0

    def test_asma_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["asma_score"] < 1.0

    def test_eigenvalues_nonempty(self, model):
        result = model.compute({})
        assert len(result["eigenvalues"]) > 0

    def test_diagonal_2x2_eigenvalues(self, model):
        M = [[4.0, 0.0], [0.0, 9.0]]
        result = model.compute({"operator_matrix": M})
        eigs = sorted(result["eigenvalues"])
        assert abs(eigs[0] - 4.0) < 1.0
        assert abs(eigs[1] - 9.0) < 1.0

    def test_larger_matrix_larger_spectral_radius(self, model):
        r_small = model.compute({"operator_matrix": [[1.0, 0.0], [0.0, 1.0]]})
        r_large = model.compute({"operator_matrix": [[10.0, 0.0], [0.0, 10.0]]})
        assert r_large["spectral_radius"] > r_small["spectral_radius"]

    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 5
