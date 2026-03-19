#!/usr/bin/env python3
"""Tests for AlAleemObservableAlgebra (QSM-588)."""
import pytest
from science.al_aleem_observable_algebra.al_aleem_observable_algebra import AlAleemObservableAlgebra


class TestAlAleemObservableAlgebra:

    @pytest.fixture
    def model(self):
        return AlAleemObservableAlgebra()

    def test_initialization(self, model):
        assert model.model_id == "QSM-588"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("CSCO" in s or "commut" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("commutator_norm", "commutes", "uncertainty_bound", "a_is_diagonal", "b_is_diagonal"):
            assert key in result

    def test_diagonal_commute(self, model):
        result = model.compute({
            "A": [[1.0, 0.0], [0.0, 2.0]],
            "B": [[3.0, 0.0], [0.0, 4.0]],
        })
        assert result["commutes"] is True

    def test_diagonal_zero_commutator(self, model):
        result = model.compute({
            "A": [[1.0, 0.0], [0.0, 2.0]],
            "B": [[3.0, 0.0], [0.0, 4.0]],
        })
        assert result["commutator_norm"] < 1e-9

    def test_pauli_noncommute(self, model):
        result = model.compute({
            "A": [[0.0, 1.0], [1.0, 0.0]],
            "B": [[1.0, 0.0], [0.0, -1.0]],
        })
        assert result["commutes"] is False

    def test_zero_uncertainty_for_commuting(self, model):
        result = model.compute({})  # defaults are diagonal
        assert result["uncertainty_bound"] == 0.0

    def test_positive_uncertainty_noncommuting(self, model):
        result = model.compute({
            "A": [[0.0, 1.0], [1.0, 0.0]],
            "B": [[1.0, 0.0], [0.0, -1.0]],
        })
        assert result["uncertainty_bound"] > 0

    def test_diagonal_flags(self, model):
        result = model.compute({})
        assert result["a_is_diagonal"] is True
        assert result["b_is_diagonal"] is True

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
