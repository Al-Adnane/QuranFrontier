#!/usr/bin/env python3
"""Tests for AlNamlAntColony (QSM-327)."""
import pytest
from science.al_naml_ant_colony.al_naml_ant_colony import AlNamlAntColony


class TestAlNamlAntColony:

    @pytest.fixture
    def model(self):
        return AlNamlAntColony()

    def test_initialization(self, model):
        assert model.model_id == "QSM-327"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("τ" in e or "p_{ij}" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_ants": 5, "n_cities": 5, "n_iterations": 5, "seed": 1})
        for key in ("best_tour_length", "best_tour", "convergence", "naml_score"):
            assert key in result

    def test_tour_visits_all_cities(self, model):
        result = model.compute({"n_cities": 6, "n_ants": 5, "n_iterations": 5, "seed": 0})
        assert len(result["best_tour"]) == 6

    def test_tour_length_positive(self, model):
        result = model.compute({"n_cities": 4, "n_ants": 3, "n_iterations": 5, "seed": 7})
        assert result["best_tour_length"] > 0

    def test_naml_score_range(self, model):
        result = model.compute({"n_cities": 5, "n_ants": 5, "n_iterations": 5, "seed": 3})
        assert 0.0 <= result["naml_score"] <= 1.0

    def test_deterministic_with_seed(self, model):
        r1 = model.compute({"n_cities": 5, "n_ants": 5, "n_iterations": 5, "seed": 42})
        r2 = model.compute({"n_cities": 5, "n_ants": 5, "n_iterations": 5, "seed": 42})
        assert r1["best_tour_length"] == r2["best_tour_length"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_more_iterations_not_worse(self, model):
        r1 = model.compute({"n_cities": 6, "n_ants": 5, "n_iterations": 5, "seed": 1})
        r2 = model.compute({"n_cities": 6, "n_ants": 5, "n_iterations": 30, "seed": 1})
        # More iterations should not increase best tour length
        assert r2["best_tour_length"] <= r1["best_tour_length"] + 1.0  # small tolerance
