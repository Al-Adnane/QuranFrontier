#!/usr/bin/env python3
"""Tests for AlTawbahStateMachine (QSM-309)."""
import pytest
from science.al_tawbah_state_machine.al_tawbah_state_machine import AlTawbahStateMachine


class TestAlTawbahStateMachine:

    @pytest.fixture
    def model(self):
        return AlTawbahStateMachine()

    def test_initialization(self, model):
        assert model.model_id == "QSM-309"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("state" in s.lower() or "tawbah" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"initial_state": "sin", "n_steps": 20})
        for key in ("final_state", "state_history", "forgiveness_visits", "tawbah_score"):
            assert key in result

    def test_final_state_valid(self, model):
        result = model.compute({"initial_state": "sin", "n_steps": 30})
        assert result["final_state"] in {"sin", "remorse", "repentance", "forgiveness", "relapse"}

    def test_history_length(self, model):
        result = model.compute({"n_steps": 10})
        assert len(result["state_history"]) == 11  # initial + 10 steps

    def test_tawbah_score_range(self, model):
        result = model.compute({"n_steps": 50, "seed": 7})
        assert 0.0 <= result["tawbah_score"] <= 1.0

    def test_forgiveness_visits_nonneg(self, model):
        result = model.compute({"n_steps": 50})
        assert result["forgiveness_visits"] >= 0

    def test_start_from_forgiveness(self, model):
        result = model.compute({"initial_state": "forgiveness", "n_steps": 10})
        assert result["state_history"][0] == "forgiveness"

    def test_deterministic_seed(self, model):
        r1 = model.compute({"n_steps": 20, "seed": 123})
        r2 = model.compute({"n_steps": 20, "seed": 123})
        assert r1["state_history"] == r2["state_history"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-309"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_forgiveness_reachable_long_run(self, model):
        result = model.compute({"initial_state": "sin", "n_steps": 200, "seed": 1})
        assert result["forgiveness_visits"] > 0
