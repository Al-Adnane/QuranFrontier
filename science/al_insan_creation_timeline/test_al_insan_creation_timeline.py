#!/usr/bin/env python3
"""Tests for AlInsanCreationTimeline (QSM-376)."""
import pytest
from science.al_insan_creation_timeline.al_insan_creation_timeline import AlInsanCreationTimeline


class TestAlInsanCreationTimeline:

    @pytest.fixture
    def model(self):
        return AlInsanCreationTimeline()

    def test_initialization(self, model):
        assert model.model_id == "QSM-376"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert any("logistic" in s.lower() or "Logistic" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("N(t)" in e for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("sizes", "growth_rate", "inflection_point", "max_size", "insan_score"):
            assert key in result

    def test_sizes_length_matches_time(self, model):
        times = [0, 50, 100, 150, 200, 250]
        result = model.compute({"time_days": times, "K": 10.0})
        assert len(result["sizes"]) == len(times)

    def test_logistic_monotone_increasing(self, model):
        result = model.compute({
            "time_days": list(range(0, 300, 30)),
            "K": 10.0, "r": 0.05, "t0": 140.0,
        })
        assert result["sizes"][-1] > result["sizes"][0]

    def test_max_size_bounded_by_K(self, model):
        result = model.compute({
            "time_days": list(range(0, 300, 10)),
            "K": 10.0, "r": 0.05, "t0": 100.0,
        })
        assert result["max_size"] <= 10.0 + 1e-6

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-376"
