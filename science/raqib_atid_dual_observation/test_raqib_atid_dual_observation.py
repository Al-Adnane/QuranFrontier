#!/usr/bin/env python3
"""Tests for RaqibAtidDualObservation (QSM-659)."""
import pytest
from science.raqib_atid_dual_observation.raqib_atid_dual_observation import RaqibAtidDualObservation


class TestRaqibAtidDualObservation:

    @pytest.fixture
    def model(self):
        return RaqibAtidDualObservation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-659"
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
        for key in ("single_reliability_1", "dual_error_probability", "system_reliability"):
            assert key in result

    def test_dual_reduces_error(self, model):
        pe = 0.05
        pe_dual = model.dual_error_probability(pe, pe)
        assert pe_dual < pe

    def test_redundancy_improves_reliability(self, model):
        r = 0.9
        r_sys = model.system_reliability(r)
        assert r_sys > r

    def test_agreement_prob_range(self, model):
        Pa = model.agreement_probability(0.9)
        assert 0.0 <= Pa <= 1.0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
