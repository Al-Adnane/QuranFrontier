#!/usr/bin/env python3
"""Tests for NasPopulationDynamics (QSM-617)."""
import pytest
from science.nas_population_dynamics.nas_population_dynamics import NasPopulationDynamics


class TestNasPopulationDynamics:

    @pytest.fixture
    def model(self):
        return NasPopulationDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-617"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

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
        for key in ("final_population", "carrying_capacity", "growth_rate", "hidayah_rate", "exceeds_K"):
            assert key in result

    def test_hidayah_exceeds_K(self, model):
        result = model.compute({"N0": 100.0, "K": 1000.0, "r": 0.2,
                                  "hidayah_rate": 10.0, "dt": 0.5, "steps": 300})
        assert result["exceeds_K"] is True

    def test_no_hidayah_approaches_K(self, model):
        result = model.compute({"N0": 100.0, "K": 500.0, "r": 0.3,
                                  "hidayah_rate": 0.0, "dt": 0.5, "steps": 300})
        assert abs(result["final_population"] - 500.0) < 20.0

    def test_population_nonneg(self, model):
        result = model.compute({})
        assert result["final_population"] >= 0.0

    def test_exceeds_K_bool(self, model):
        result = model.compute({})
        assert isinstance(result["exceeds_K"], bool)

    def test_trajectory_end_list(self, model):
        result = model.compute({})
        assert isinstance(result["trajectory_end"], list)
        assert len(result["trajectory_end"]) > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
