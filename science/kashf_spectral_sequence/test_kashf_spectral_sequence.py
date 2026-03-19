#!/usr/bin/env python3
"""Tests for KashfSpectralSequence (QSM-214)."""
import math
import pytest
from science.kashf_spectral_sequence.kashf_spectral_sequence import KashfSpectralSequence


class TestKashfSpectralSequence:

    @pytest.fixture
    def model(self):
        return KashfSpectralSequence()

    def test_initialization(self, model):
        assert model.model_id == "QSM-214"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Betti" in s or "spectral" in s.lower() or "E^r" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("page_ranks", "convergence_page", "betti_numbers", "kashf_score"):
            assert key in result

    def test_page_ranks_nonempty(self, model):
        result = model.compute({})
        assert isinstance(result["page_ranks"], list)
        assert len(result["page_ranks"]) > 0

    def test_betti_numbers_nonneg(self, model):
        result = model.compute({})
        assert all(b >= 0 for b in result["betti_numbers"])

    def test_kashf_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["kashf_score"] < 1.0

    def test_convergence_page_positive(self, model):
        result = model.compute({})
        assert result["convergence_page"] >= 1

    def test_matrix_rank_helper(self, model):
        # Identity matrix should have full rank
        identity = [[1.0, 0.0], [0.0, 1.0]]
        assert model._matrix_rank(identity) == 2

    def test_matrix_rank_singular(self, model):
        # Rank-deficient matrix
        mat = [[1.0, 2.0], [2.0, 4.0]]
        assert model._matrix_rank(mat) == 1

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)

    def test_islamic_source(self, model):
        assert "kashf" in model.islamic_source.lower() or "Hujwiri" in model.islamic_source
