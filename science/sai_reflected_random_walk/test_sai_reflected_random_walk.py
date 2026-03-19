#!/usr/bin/env python3
"""Tests for SaiReflectedRandomWalk (QSM-202)."""
import pytest
from science.sai_reflected_random_walk.sai_reflected_random_walk import SaiReflectedRandomWalk


class TestSaiReflectedRandomWalk:

    @pytest.fixture
    def model(self):
        return SaiReflectedRandomWalk()

    def test_initialization(self, model):
        assert model.model_id == "QSM-202"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"n_steps": 100, "step_size": 1.0, "L": 420.0, "seed": 0})
        for key in ("n_reversals", "final_position", "mean_position", "persistence", "sai_score"):
            assert key in result

    def test_final_position_in_bounds(self, model):
        result = model.compute({"n_steps": 500, "L": 420.0, "seed": 7})
        assert 0.0 <= result["final_position"] <= 420.0

    def test_mean_position_in_bounds(self, model):
        result = model.compute({"n_steps": 500, "L": 100.0, "seed": 7})
        assert 0.0 <= result["mean_position"] <= 100.0

    def test_reversals_positive(self, model):
        result = model.compute({"n_steps": 700, "step_size": 1.0, "L": 420.0, "seed": 42})
        assert result["n_reversals"] > 0

    def test_sai_score_range(self, model):
        result = model.compute({"n_steps": 700, "L": 420.0, "seed": 42})
        assert 0.0 <= result["sai_score"] <= 1.0

    def test_persistence_range(self, model):
        result = model.compute({"n_steps": 200, "L": 420.0, "seed": 1})
        assert 0.0 <= result["persistence"] <= 1.0

    def test_seed_reproducibility(self, model):
        r1 = model.compute({"n_steps": 100, "seed": 99})
        r2 = model.compute({"n_steps": 100, "seed": 99})
        assert r1["final_position"] == r2["final_position"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
