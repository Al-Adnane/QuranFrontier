#!/usr/bin/env python3
"""Tests for HimarDonkeyLoadMechanics (QSM-636)."""
import pytest
from science.himar_donkey_load_mechanics.himar_donkey_load_mechanics import HimarDonkeyLoadMechanics


class TestHimarDonkeyLoadMechanics:

    @pytest.fixture
    def model(self):
        return HimarDonkeyLoadMechanics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-636"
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
        for key in ("optimal_load_N", "joint_force_N", "vocal_freq_Hz"):
            assert key in result

    def test_load_scales_with_mass(self, model):
        W1 = model.optimal_load_N(100.0)
        W2 = model.optimal_load_N(200.0)
        assert abs(W2 / W1 - 2.0) < 0.001

    def test_load_increases_joint_force(self, model):
        F_no_load = model.joint_force_N(120.0, 0.0)
        F_load = model.joint_force_N(120.0, 40.0)
        assert F_load > F_no_load

    def test_vocal_freq_positive(self, model):
        f = model.vocal_frequency(0.03, 2.0, 5e-4)
        assert f > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
