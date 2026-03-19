#!/usr/bin/env python3
"""Tests for AlAwwalOriginBoundary (QSM-599)."""
import math
import pytest
from science.al_awwal_origin_boundary.al_awwal_origin_boundary import AlAwwalOriginBoundary


class TestAlAwwalOriginBoundary:

    @pytest.fixture
    def model(self):
        return AlAwwalOriginBoundary()

    def test_initialization(self, model):
        assert model.model_id == "QSM-599"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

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
        result = model.compute({"psi_0": 1.0, "omega": 1.0, "t": 0.0})
        for key in ("psi_at_t", "psi_awwal", "origin_signature", "energy", "initial_energy"):
            assert key in result

    def test_initial_condition(self, model):
        result = model.compute({"psi_0": 2.0, "psi_dot_0": 0.0, "omega": 1.0, "t": 0.0})
        assert abs(result["psi_at_t"] - 2.0) < 1e-10

    def test_energy_conserved(self, model):
        for t in [0.5, 1.0, 2.0, 5.0]:
            result = model.compute({"psi_0": 1.0, "psi_dot_0": 0.0, "omega": 2.0, "t": t})
            assert abs(result["energy"] - result["initial_energy"]) < 1e-8

    def test_origin_signature_nonneg(self, model):
        result = model.compute({"psi_0": -1.0})
        assert result["origin_signature"] >= 0

    def test_psi_awwal_equals_psi0(self, model):
        result = model.compute({"psi_0": 3.0})
        assert result["psi_awwal"] == 3.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
