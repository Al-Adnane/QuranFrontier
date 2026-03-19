#!/usr/bin/env python3
"""Tests for AlJumuahSynchronization (QSM-362)."""
import pytest
from science.al_jumuah_synchronization.al_jumuah_synchronization import AlJumuahSynchronization


class TestAlJumuahSynchronization:

    @pytest.fixture
    def model(self):
        return AlJumuahSynchronization()

    def test_initialization(self, model):
        assert model.model_id == "QSM-362"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert any("Kuramoto" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_required_keys(self, model):
        result = model.compute({"n_oscillators": 5, "coupling": 1.0, "n_steps": 50})
        for key in ("order_parameter", "synchronization_achieved", "critical_coupling", "jumuah_score"):
            assert key in result

    def test_order_parameter_range(self, model):
        result = model.compute({"n_oscillators": 8, "coupling": 0.5, "n_steps": 100})
        assert 0.0 <= result["order_parameter"] <= 1.0

    def test_identical_frequencies_sync(self, model):
        result = model.compute({
            "n_oscillators": 5,
            "frequencies": [1.0, 1.0, 1.0, 1.0, 1.0],
            "coupling": 2.0,
            "n_steps": 200,
        })
        assert result["synchronization_achieved"] is True

    def test_jumuah_score_equals_order(self, model):
        result = model.compute({"n_oscillators": 5, "coupling": 1.0, "n_steps": 50})
        assert abs(result["jumuah_score"] - result["order_parameter"]) < 1e-10

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-362"
