#!/usr/bin/env python3
"""Tests for AlHaqqahSingularity (QSM-369)."""
import pytest
from science.al_haqqah_singularity.al_haqqah_singularity import AlHaqqahSingularity


class TestAlHaqqahSingularity:

    @pytest.fixture
    def model(self):
        return AlHaqqahSingularity()

    def test_initialization(self, model):
        assert model.model_id == "QSM-369"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert any("blow" in s.lower() or "singularity" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("y₀" in e or "y0" in e for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("blow_up_time", "max_value", "singularity_detected", "haqqah_score"):
            assert key in result

    def test_blow_up_time_y0_1(self, model):
        result = model.compute({
            "equation_params": {"y0": 1.0},
            "t_values": [0.0, 0.5],
        })
        assert abs(result["blow_up_time"] - 1.0) < 1e-9

    def test_blow_up_time_y0_2(self, model):
        result = model.compute({
            "equation_params": {"y0": 2.0},
            "t_values": [0.0, 0.25],
        })
        assert abs(result["blow_up_time"] - 0.5) < 1e-9

    def test_singularity_near_blow_up(self, model):
        result = model.compute({
            "equation_params": {"y0": 1.0},
            "t_values": [0.0, 0.999],
        })
        assert result["singularity_detected"] is True

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-369"
