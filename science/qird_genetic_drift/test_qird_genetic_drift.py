#!/usr/bin/env python3
"""Tests for QirdGeneticDrift (QSM-670)."""
import pytest
from science.qird_genetic_drift.qird_genetic_drift import QirdGeneticDrift


class TestQirdGeneticDrift:

    @pytest.fixture
    def model(self):
        return QirdGeneticDrift()

    def test_initialization(self, model):
        assert model.model_id == "QSM-670"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("drift_variance", "drift_sd", "fixation_prob"):
            assert key in result

    def test_larger_pop_smaller_drift(self, model):
        r_small = model.compute({"effective_pop": 10})
        r_large = model.compute({"effective_pop": 1000})
        assert r_large["drift_variance"] < r_small["drift_variance"]

    def test_max_variance_at_half(self, model):
        r_mid = model.compute({"allele_freq": 0.5, "effective_pop": 100})
        r_edge = model.compute({"allele_freq": 0.9, "effective_pop": 100})
        assert r_mid["drift_variance"] > r_edge["drift_variance"]

    def test_drift_variance_positive(self, model):
        result = model.compute({})
        assert result["drift_variance"] > 0

    def test_cumulative_drift_grows_with_generations(self, model):
        r1 = model.compute({"generations": 1})
        r10 = model.compute({"generations": 100})
        assert r10["cumulative_drift"] > r1["cumulative_drift"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
