#!/usr/bin/env python3
"""Tests for FasadMoralThermodynamics (QSM-518)."""
import math
import pytest
from science.fasad_moral_thermodynamics.fasad_moral_thermodynamics import FasadMoralThermodynamics


class TestFasadMoralThermodynamics:

    @pytest.fixture
    def model(self):
        return FasadMoralThermodynamics()

    @pytest.fixture
    def default_inputs(self):
        return {
            "n_agents": 100,
            "guidance_level": 0.7,
            "initial_disorder": 0.3,
            "time_steps": 10,
        }

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-518"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "30:41" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("entropy" in s.lower() or "S =" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("S" in e for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("entropy_trajectory", "final_entropy", "max_entropy",
                    "fasad_index", "negentropy_rate", "equilibrium_reached",
                    "disorder_fraction"):
            assert key in result

    def test_entropy_trajectory_length(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert len(result["entropy_trajectory"]) == default_inputs["time_steps"] + 1

    def test_final_entropy_bounded(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["final_entropy"] <= result["max_entropy"] + 1e-10
        assert result["final_entropy"] >= 0

    def test_disorder_fraction_range(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert 0.0 <= result["disorder_fraction"] <= 1.0

    def test_fasad_index_nonneg(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["fasad_index"] >= 0

    def test_guidance_reduces_entropy(self, model):
        r_high = model.compute({"n_agents": 100, "guidance_level": 0.9,
                                 "initial_disorder": 0.5, "time_steps": 20})
        r_low = model.compute({"n_agents": 100, "guidance_level": 0.0,
                                "initial_disorder": 0.5, "time_steps": 20})
        assert r_high["final_entropy"] <= r_low["final_entropy"]

    def test_max_entropy_formula(self, model):
        # S_max for n=2 should be k*ln(2)
        result = model.compute({"n_agents": 2, "guidance_level": 0.0,
                                 "initial_disorder": 1.0, "time_steps": 0})
        assert abs(result["max_entropy"] - math.log(2)) < 1e-10

    def test_negentropy_rate_zero_for_no_guidance(self, model):
        result = model.compute({"n_agents": 100, "guidance_level": 0.0,
                                 "initial_disorder": 0.3, "time_steps": 5})
        assert result["negentropy_rate"] == 0.0

    def test_negentropy_positive_with_guidance(self, model):
        result = model.compute({"n_agents": 100, "guidance_level": 0.5,
                                 "initial_disorder": 0.3, "time_steps": 5})
        assert result["negentropy_rate"] > 0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "final_entropy" in result

    def test_equilibrium_boolean(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result["equilibrium_reached"], bool)

    # verify()
    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-518"
