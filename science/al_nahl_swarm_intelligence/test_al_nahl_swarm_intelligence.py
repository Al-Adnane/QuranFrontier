#!/usr/bin/env python3
"""Tests for AlNahlSwarmIntelligence (QSM-316)."""
import pytest
from science.al_nahl_swarm_intelligence.al_nahl_swarm_intelligence import AlNahlSwarmIntelligence


class TestAlNahlSwarmIntelligence:

    @pytest.fixture
    def model(self):
        return AlNahlSwarmIntelligence()

    def test_initialization(self, model):
        assert model.model_id == "QSM-316"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("PSO" in s or "swarm" in s.lower() or "particle" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("v_" in e or "PSO" in e or "swarm" in e.lower() for e in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("best_position", "best_value", "convergence_iterations", "swarm_score"):
            assert key in result

    def test_best_position_near_optimum(self, model):
        result = model.compute({"n_particles": 30, "n_iterations": 100, "seed": 1})
        assert abs(result["best_position"] - 3.0) < 1.0

    def test_best_value_nonneg(self, model):
        result = model.compute({"n_particles": 10, "n_iterations": 50})
        assert result["best_value"] >= 0.0

    def test_swarm_score_range(self, model):
        result = model.compute({})
        assert 0.0 < result["swarm_score"] <= 1.0

    def test_more_iterations_better(self, model):
        r1 = model.compute({"n_particles": 10, "n_iterations": 5, "seed": 5})
        r2 = model.compute({"n_particles": 10, "n_iterations": 200, "seed": 5})
        assert r2["best_value"] <= r1["best_value"] + 1e-9

    def test_convergence_iterations_valid(self, model):
        result = model.compute({"n_particles": 30, "n_iterations": 100, "seed": 0})
        assert 1 <= result["convergence_iterations"] <= 100

    def test_deterministic_seed(self, model):
        r1 = model.compute({"seed": 77})
        r2 = model.compute({"seed": 77})
        assert abs(r1["best_position"] - r2["best_position"]) < 1e-12

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-316"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_best_value_with_many_particles(self, model):
        result = model.compute({"n_particles": 50, "n_iterations": 200, "seed": 42})
        assert result["best_value"] < 0.1
