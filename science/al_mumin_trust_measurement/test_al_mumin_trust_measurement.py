#!/usr/bin/env python3
"""Tests for AlMuminTrustMeasurement (QSM-580)."""
import pytest
from science.al_mumin_trust_measurement.al_mumin_trust_measurement import AlMuminTrustMeasurement


class TestAlMuminTrustMeasurement:

    @pytest.fixture
    def model(self):
        return AlMuminTrustMeasurement()

    def test_initialization(self, model):
        assert model.model_id == "QSM-580"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("M_aman" in s or "aman" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("security_prob", "trust_expectation", "state_norm", "post_measurement"):
            assert key in result

    def test_full_security_aligned(self, model):
        result = model.compute({"psi": [1.0, 0.0], "aman_state": [1.0, 0.0]})
        assert abs(result["security_prob"] - 1.0) < 1e-9

    def test_zero_security_orthogonal(self, model):
        result = model.compute({"psi": [0.0, 1.0], "aman_state": [1.0, 0.0]})
        assert abs(result["security_prob"]) < 1e-9

    def test_partial_security(self, model):
        result = model.compute({"psi": [0.6, 0.8], "aman_state": [1.0, 0.0]})
        assert abs(result["security_prob"] - 0.36) < 0.01

    def test_prob_in_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["security_prob"] <= 1.0

    def test_trust_equals_security(self, model):
        result = model.compute({"psi": [0.8, 0.6], "aman_state": [1.0, 0.0]})
        assert abs(result["trust_expectation"] - result["security_prob"]) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
