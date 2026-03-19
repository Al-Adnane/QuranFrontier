#!/usr/bin/env python3
"""Tests for AlRafiElevationPotential (QSM-592)."""
import pytest
from science.al_rafi_elevation_potential.al_rafi_elevation_potential import AlRafiElevationPotential


class TestAlRafiElevationPotential:

    @pytest.fixture
    def model(self):
        return AlRafiElevationPotential()

    def test_initialization(self, model):
        assert model.model_id == "QSM-592"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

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
        result = model.compute({"mass": 1.0, "g": 9.81, "height": 1.0})
        for key in ("delta_energy", "work_done", "h_jannah", "lifting_force"):
            assert key in result

    def test_energy_positive(self, model):
        result = model.compute({"mass": 1.0, "g": 9.81, "height": 5.0})
        assert result["delta_energy"] > 0

    def test_work_equals_energy(self, model):
        result = model.compute({"mass": 2.0, "g": 9.81, "height": 3.0})
        assert abs(result["work_done"] - result["delta_energy"]) < 1e-10

    def test_linearity_in_height(self, model):
        r1 = model.compute({"mass": 1.0, "height": 1.0})
        r2 = model.compute({"mass": 1.0, "height": 2.0})
        assert abs(r2["delta_energy"] / r1["delta_energy"] - 2.0) < 1e-10

    def test_linearity_in_mass(self, model):
        r1 = model.compute({"mass": 1.0, "height": 1.0})
        r2 = model.compute({"mass": 3.0, "height": 1.0})
        assert abs(r2["delta_energy"] / r1["delta_energy"] - 3.0) < 1e-10

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
