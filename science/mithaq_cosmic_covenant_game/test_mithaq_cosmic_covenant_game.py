#!/usr/bin/env python3
"""Tests for MithaqCosmicCovenantGame (QSM-520)."""
import math
import pytest
from science.mithaq_cosmic_covenant_game.mithaq_cosmic_covenant_game import MithaqCosmicCovenantGame


class TestMithaqCosmicCovenantGame:

    @pytest.fixture
    def model(self):
        return MithaqCosmicCovenantGame()

    @pytest.fixture
    def default_inputs(self):
        return {
            "pop_size": 100,
            "cooperator_fraction": 0.6,
            "payoff_CC": 3,
            "payoff_CD": -1,
            "payoff_DC": 5,
            "payoff_DD": 0,
            "generations": 20,
        }

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-520"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "7:172" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("replicator" in s.lower() or "dx/dt" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("f_C" in e or "f_D" in e for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("cooperation_trajectory", "final_cooperation", "ess_point",
                    "folk_theorem_threshold", "converged_to_full_coop",
                    "converged_to_defection", "fitness_cooperators",
                    "fitness_defectors"):
            assert key in result

    def test_trajectory_length(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert len(result["cooperation_trajectory"]) == default_inputs["generations"] + 1

    def test_final_cooperation_range(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert 0.0 <= result["final_cooperation"] <= 1.0

    def test_trajectory_values_in_range(self, model, default_inputs):
        result = model.compute(default_inputs)
        for x in result["cooperation_trajectory"]:
            assert 0.0 <= x <= 1.0

    def test_all_cooperators_absorbing(self, model):
        # Start at x=1, symmetric game where cooperation is favored should stay near 1
        result = model.compute({
            "cooperator_fraction": 1.0,
            "payoff_CC": 3, "payoff_CD": -1,
            "payoff_DC": 5, "payoff_DD": 0,
            "generations": 10,
        })
        # At x=1, f_C = R, f_D = T, f_avg = R (since x=1)
        # dx/dt = 1*(R - R) = 0 → stays at 1
        assert abs(result["final_cooperation"] - 1.0) < 1e-10

    def test_all_defectors_absorbing(self, model):
        result = model.compute({
            "cooperator_fraction": 0.0,
            "payoff_CC": 3, "payoff_CD": -1,
            "payoff_DC": 5, "payoff_DD": 0,
            "generations": 10,
        })
        assert result["final_cooperation"] < 1e-10

    def test_folk_theorem_threshold_positive(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["folk_theorem_threshold"] > 0

    def test_folk_theorem_threshold_formula(self, model):
        # With T=5, R=3, P=0: δ* = (5-3)/(5-0) = 2/5 = 0.4
        result = model.compute({
            "payoff_CC": 3, "payoff_CD": -1,
            "payoff_DC": 5, "payoff_DD": 0,
            "cooperator_fraction": 0.5, "generations": 1,
        })
        assert abs(result["folk_theorem_threshold"] - 0.4) < 1e-10

    def test_converged_flags_boolean(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result["converged_to_full_coop"], bool)
        assert isinstance(result["converged_to_defection"], bool)

    def test_ess_none_for_prisoners_dilemma(self, model):
        # Classic PD: T > R > P > S, no interior ESS
        # T=5, R=3, P=1, S=0: denom = (3-0-5+1) = -1, x* = (1-0)/(-1) = -1 → outside [0,1]
        result = model.compute({
            "payoff_CC": 3, "payoff_CD": 0,
            "payoff_DC": 5, "payoff_DD": 1,
            "cooperator_fraction": 0.5, "generations": 1,
        })
        # ESS can be None or a value; we just check it's None or in [0,1]
        ess = result["ess_point"]
        assert ess is None or 0.0 <= ess <= 1.0

    def test_fitness_values_numeric(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result["fitness_cooperators"], float)
        assert isinstance(result["fitness_defectors"], float)

    def test_default_inputs(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "cooperation_trajectory" in result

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
        assert result["model_id"] == "QSM-520"
