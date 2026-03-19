#!/usr/bin/env python3
"""Tests for AlSaffatOrderingTheory (QSM-337)."""
import pytest
from science.al_saffat_ordering_theory.al_saffat_ordering_theory import AlSaffatOrderingTheory


class TestAlSaffatOrderingTheory:

    @pytest.fixture
    def model(self):
        return AlSaffatOrderingTheory()

    def test_initialization(self, model):
        assert model.model_id == "QSM-337"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("I_max" in e or "inversion" in e.lower() for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("sorted", "n_comparisons", "n_inversions", "inversion_distance", "saffat_score"):
            assert key in result

    def test_sort_correctness_merge(self, model):
        result = model.compute({"sequence": [3, 1, 4, 1, 5, 9, 2, 6], "algorithm": "merge"})
        assert result["sorted"] == sorted([3, 1, 4, 1, 5, 9, 2, 6])

    def test_sort_correctness_bubble(self, model):
        result = model.compute({"sequence": [5, 3, 8, 1], "algorithm": "bubble"})
        assert result["sorted"] == [1, 3, 5, 8]

    def test_inversions_sorted_zero(self, model):
        result = model.compute({"sequence": [1, 2, 3, 4, 5]})
        assert result["n_inversions"] == 0

    def test_inversions_reversed_max(self, model):
        seq = [4, 3, 2, 1]
        result = model.compute({"sequence": seq})
        n = len(seq)
        assert result["n_inversions"] == n * (n - 1) // 2

    def test_inversion_distance_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["inversion_distance"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
