#!/usr/bin/env python3
"""Tests for NamlAntPheromone (QSM-631)."""
import pytest
from science.naml_ant_pheromone.naml_ant_pheromone import NamlAntPheromone


class TestNamlAntPheromone:

    @pytest.fixture
    def model(self):
        return NamlAntPheromone()

    def test_initialization(self, model):
        assert model.model_id == "QSM-631"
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
        result = model.compute({"distances": [10.0, 20.0]})
        for key in ("tau_final", "best_path_index", "best_distance"):
            assert key in result

    def test_pheromone_evaporates(self, model):
        tau_new = model.pheromone_update(1.0, 0.5, 0.0)
        assert tau_new < 1.0

    def test_heuristic_shorter_higher(self, model):
        assert model.heuristic(5.0) > model.heuristic(20.0)

    def test_aco_finds_shortest(self, model):
        result = model.simulate_pheromone_convergence([5.0, 20.0, 15.0], iterations=100)
        assert result["best_path_index"] == 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
