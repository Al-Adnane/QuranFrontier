#!/usr/bin/env python3
"""Tests for IdolaIdolEquilibrium (QSM-655)."""
import pytest
from science.idola_idol_equilibrium.idola_idol_equilibrium import IdolaIdolEquilibrium


class TestIdolaIdolEquilibrium:

    @pytest.fixture
    def model(self):
        return IdolaIdolEquilibrium()

    def test_initialization(self, model):
        assert model.model_id == "QSM-655"
        assert model.name is not None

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
        result = model.compute({})
        for key in ("nash_equilibria", "pareto_best_ne", "n_equilibria"):
            assert key in result

    def test_stag_hunt_two_ne(self, model):
        matrix = [[(4, 4), (0, 3)], [(3, 0), (2, 2)]]
        ne = model.find_all_nash(matrix)
        assert len(ne) == 2

    def test_pareto_dominance(self, model):
        assert model.pareto_dominates((4, 4), (2, 2))

    def test_prisoners_dilemma_one_ne(self, model):
        pd = [[(3, 3), (0, 5)], [(5, 0), (1, 1)]]
        ne = model.find_all_nash(pd)
        assert len(ne) == 1 and ne[0] == (1, 1)

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
