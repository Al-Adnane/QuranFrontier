#!/usr/bin/env python3
"""Tests for QirdPrimateEvolution (QSM-635)."""
import pytest
from science.qird_primate_evolution.qird_primate_evolution import QirdPrimateEvolution


class TestQirdPrimateEvolution:

    @pytest.fixture
    def model(self):
        return QirdPrimateEvolution()

    def test_initialization(self, model):
        assert model.model_id == "QSM-635"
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
        for key in ("jc_distance", "divergence_time_years", "divergence_time_mya"):
            assert key in result

    def test_jc_corrects_upward(self, model):
        p = 0.05
        d = model.jukes_cantor_distance(p)
        assert d > p

    def test_human_chimp_divergence_range(self, model):
        result = model.compute({"p_observed": 0.012})
        assert 4.0 < result["divergence_time_mya"] < 10.0

    def test_distance_monotone(self, model):
        d1 = model.jukes_cantor_distance(0.01)
        d2 = model.jukes_cantor_distance(0.1)
        assert d2 > d1

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
