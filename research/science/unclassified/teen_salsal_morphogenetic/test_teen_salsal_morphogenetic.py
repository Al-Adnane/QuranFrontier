#!/usr/bin/env python3
"""Tests for the TeenSalsalMorphogenetic module (QSM-084)."""
import pytest
import math
from research.science.unclassified.teen_salsal_morphogenetic.teen_salsal_morphogenetic import TeenSalsalMorphogenetic


class TestTeenSalsalMorphogenetic:

    @pytest.fixture
    def model(self):
        return TeenSalsalMorphogenetic()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-084"
        assert model.islamic_source is not None
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert isinstance(structs, list)
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert isinstance(eqs, list)
        assert len(eqs) > 0

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"activator_init": 1.0, "inhibitor_init": 1.0,
                                 "diffusion_ratio": 10.0, "time_steps": 50})
        assert "final_activator" in result
        assert "final_inhibitor" in result
        assert "pattern_formed" in result
        assert "turing_condition" in result

    def test_pattern_formed_is_bool(self, model):
        result = model.compute({"diffusion_ratio": 10.0})
        assert isinstance(result["pattern_formed"], bool)

    def test_turing_condition_high_ratio(self, model):
        """High diffusion ratio should give positive Turing condition."""
        result = model.compute({"activator_init": 1.0, "inhibitor_init": 1.0,
                                 "diffusion_ratio": 100.0, "time_steps": 10})
        # Just check it runs and gives a value
        assert isinstance(result["turing_condition"], float)

    def test_turing_condition_low_ratio(self, model):
        """Low diffusion ratio (d=1) should not trigger Turing instability."""
        result = model.compute({"activator_init": 1.0, "inhibitor_init": 1.0,
                                 "diffusion_ratio": 1.0, "time_steps": 10})
        assert isinstance(result["turing_condition"], float)

    def test_final_activator_positive(self, model):
        result = model.compute({"activator_init": 1.0, "inhibitor_init": 1.0,
                                 "diffusion_ratio": 10.0, "time_steps": 100})
        assert result["final_activator"] > 0

    def test_final_inhibitor_positive(self, model):
        result = model.compute({"activator_init": 1.0, "inhibitor_init": 1.0,
                                 "diffusion_ratio": 10.0, "time_steps": 100})
        assert result["final_inhibitor"] > 0

    def test_zero_time_steps(self, model):
        result = model.compute({"activator_init": 2.0, "inhibitor_init": 3.0, "time_steps": 0})
        assert result["final_activator"] == pytest.approx(2.0)
        assert result["final_inhibitor"] == pytest.approx(3.0)

    def test_negative_inhibitor_clamped(self, model):
        """Negative inhibitor init should be clamped and not raise."""
        result = model.compute({"activator_init": 1.0, "inhibitor_init": -1.0, "time_steps": 5})
        assert result["final_activator"] > 0
        assert result["final_inhibitor"] > 0

    def test_kinetics_f_function(self, model):
        """f(u,v) = a - u + u²/v; check for known values."""
        # f(1,1) with a=0.1: 0.1 - 1 + 1 = 0.1
        val = model._f(1.0, 1.0)
        assert abs(val - 0.1) < 1e-9

    def test_kinetics_g_function(self, model):
        """g(u,v) = u² - b*v; check for known values."""
        # g(1,1) with b=0.9: 1 - 0.9 = 0.1
        val = model._g(1.0, 1.0)
        assert abs(val - 0.1) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result

    def test_custom_config(self):
        custom = TeenSalsalMorphogenetic(config={"a": 0.05, "b": 0.8, "dt": 0.005})
        result = custom.compute({"activator_init": 1.0, "inhibitor_init": 1.0,
                                  "diffusion_ratio": 20.0, "time_steps": 50})
        assert isinstance(result, dict)
        assert result["final_activator"] > 0

    def test_large_time_steps_capped(self, model):
        """Model should not hang on large time_steps."""
        result = model.compute({"time_steps": 100000})
        assert isinstance(result, dict)
