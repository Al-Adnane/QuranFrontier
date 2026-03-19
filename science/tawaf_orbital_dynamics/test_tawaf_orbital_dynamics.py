#!/usr/bin/env python3
"""Tests for TawafOrbitalDynamics (QSM-201)."""
import math
import pytest
from science.tawaf_orbital_dynamics.tawaf_orbital_dynamics import TawafOrbitalDynamics


class TestTawafOrbitalDynamics:

    @pytest.fixture
    def model(self):
        return TawafOrbitalDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-201"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("angular" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("L" in e for e in eqs)

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"radius": 20.0, "mass": 70.0, "omega": 0.1, "n_revolutions": 7})
        for key in ("angular_momentum", "orbital_period", "total_angle", "kinetic_energy", "tawaf_score"):
            assert key in result

    def test_angular_momentum_formula(self, model):
        result = model.compute({"radius": 10.0, "mass": 50.0, "omega": 0.2})
        expected = 50.0 * 10.0 ** 2 * 0.2
        assert abs(result["angular_momentum"] - expected) < 1e-9

    def test_tawaf_score_range(self, model):
        result = model.compute({"radius": 20.0, "mass": 70.0, "omega": 0.1})
        assert 0.0 <= result["tawaf_score"] < 1.0

    def test_total_angle_seven_circuits(self, model):
        result = model.compute({"n_revolutions": 7})
        assert abs(result["total_angle"] - 14.0 * math.pi) < 1e-9

    def test_kinetic_energy_positive(self, model):
        result = model.compute({"radius": 20.0, "mass": 70.0, "omega": 0.1})
        assert result["kinetic_energy"] > 0.0

    def test_angular_momentum_scales_with_mass(self, model):
        r1 = model.compute({"radius": 20.0, "mass": 70.0, "omega": 0.1})
        r2 = model.compute({"radius": 20.0, "mass": 140.0, "omega": 0.1})
        assert abs(r2["angular_momentum"] / r1["angular_momentum"] - 2.0) < 1e-9

    def test_orbital_period_formula(self, model):
        result = model.compute({"omega": 0.5})
        assert abs(result["orbital_period"] - 2.0 * math.pi / 0.5) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
