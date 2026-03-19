#!/usr/bin/env python3
"""Tests for QabdBastOscillator (QSM-211)."""
import math
import pytest
from science.qabd_bast_oscillator.qabd_bast_oscillator import QabdBastOscillator


class TestQabdBastOscillator:

    @pytest.fixture
    def model(self):
        return QabdBastOscillator()

    def test_initialization(self, model):
        assert model.model_id == "QSM-211"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("damped" in s.lower() or "oscillat" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("exp" in eq for eq in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.1})
        for key in ("positions", "qabd_duration", "bast_duration", "energy", "qabd_bast_ratio", "score"):
            assert key in result

    def test_positions_list(self, model):
        result = model.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.1})
        assert isinstance(result["positions"], list)
        assert len(result["positions"]) > 0

    def test_durations_sum_leq_one(self, model):
        result = model.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.1})
        total = result["qabd_duration"] + result["bast_duration"]
        assert total <= 1.0 + 1e-9  # may not sum to 1 if some points are exactly 0

    def test_score_range(self, model):
        result = model.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.1})
        assert 0.0 < result["score"] <= 1.0

    def test_energy_nonneg(self, model):
        result = model.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.1})
        assert result["energy"] >= 0.0

    def test_higher_damping_lower_energy(self, model):
        r_low = model.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.05})
        r_high = model.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.5})
        assert r_low["energy"] > r_high["energy"]

    def test_custom_t_values(self, model):
        t_vals = [0.0, 0.5, 1.0, 1.5, 2.0]
        result = model.compute({"amplitude": 1.0, "omega": 2.0, "damping": 0.1, "t_values": t_vals})
        assert len(result["positions"]) == len(t_vals)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "qabd" in model.islamic_source.lower() or "Qushayri" in model.islamic_source
