#!/usr/bin/env python3
"""Tests for SurTrumpetShockwave (QSM-234)."""
import math
import pytest
from science.sur_trumpet_shockwave.sur_trumpet_shockwave import SurTrumpetShockwave


class TestSurTrumpetShockwave:

    @pytest.fixture
    def model(self):
        return SurTrumpetShockwave()

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-234"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "39" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("Burgers" in s or "shock" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 4

    # compute() contract
    def test_compute_default_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("wave_profile", "shock_position", "shock_strength",
                    "energy_dissipated", "sur_score"):
            assert key in result, f"Missing key: {key}"

    def test_wave_profile_is_list(self, model):
        result = model.compute({})
        assert isinstance(result["wave_profile"], list)
        assert len(result["wave_profile"]) > 0

    def test_shock_strength_nonneg(self, model):
        result = model.compute({})
        assert result["shock_strength"] >= 0.0

    def test_sur_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["sur_score"] < 1.0

    def test_energy_dissipated_nonneg(self, model):
        result = model.compute({})
        assert result["energy_dissipated"] >= 0.0

    def test_larger_amplitude_larger_shock(self, model):
        r_small = model.compute({"initial_amplitude": 0.5, "time": 0.5})
        r_large = model.compute({"initial_amplitude": 2.0, "time": 0.5})
        assert r_large["shock_strength"] >= r_small["shock_strength"]

    def test_custom_x_values(self, model):
        import math as _math
        x = [_math.pi * i / 16 for i in range(32)]
        result = model.compute({"x_values": x, "time": 0.2})
        assert len(result["wave_profile"]) == 32

    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 5
