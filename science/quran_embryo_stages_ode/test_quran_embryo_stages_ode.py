#!/usr/bin/env python3
"""Tests for QuranEmbryoStagesOde (QSM-516)."""
import math
import pytest
from science.quran_embryo_stages_ode.quran_embryo_stages_ode import QuranEmbryoStagesOde


class TestQuranEmbryoStagesOde:

    @pytest.fixture
    def model(self):
        return QuranEmbryoStagesOde()

    @pytest.fixture
    def default_inputs(self):
        return {
            "initial_cells": 1,
            "stage_durations": [6, 22, 28, 84],
            "growth_rates": [1.0, 0.8, 0.5, 0.2],
        }

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-516"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "23:12" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("ODE" in s or "dN" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("N(t)" in e or "dN" in e for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("stage_populations", "stage_names", "alaqa_index",
                    "doubling_times", "total_days", "growth_ratios", "final_cell_count"):
            assert key in result

    def test_four_stages(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert len(result["stage_populations"]) == 4
        assert len(result["stage_names"]) == 4

    def test_stage_names(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["stage_names"][0] == "nutfa"
        assert result["stage_names"][1] == "alaqa"
        assert result["stage_names"][2] == "mudgha"

    def test_monotone_growth(self, model, default_inputs):
        result = model.compute(default_inputs)
        pops = result["stage_populations"]
        for i in range(1, len(pops)):
            assert pops[i] >= pops[i - 1]

    def test_exponential_growth_exact(self, model):
        # With r=1, t=1, N0=1 → N=e
        result = model.compute({
            "initial_cells": 1,
            "stage_durations": [1, 1, 1, 1],
            "growth_rates": [1.0, 0.0, 0.0, 0.0],
        })
        assert abs(result["stage_populations"][0] - math.exp(1.0)) < 1e-10

    def test_alaqa_index_positive(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["alaqa_index"] > 0

    def test_doubling_times_positive(self, model, default_inputs):
        result = model.compute(default_inputs)
        for dt in result["doubling_times"]:
            assert dt > 0

    def test_total_days(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["total_days"] == sum(default_inputs["stage_durations"])

    def test_final_cell_count_equals_last_stage(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["final_cell_count"] == result["stage_populations"][-1]

    def test_growth_ratios_positive(self, model, default_inputs):
        result = model.compute(default_inputs)
        for gr in result["growth_ratios"]:
            assert gr > 0

    def test_higher_rate_more_cells(self, model):
        r_low = model.compute({"initial_cells": 1, "stage_durations": [6, 22, 28, 84],
                                "growth_rates": [0.1, 0.1, 0.1, 0.1]})
        r_high = model.compute({"initial_cells": 1, "stage_durations": [6, 22, 28, 84],
                                 "growth_rates": [1.0, 0.8, 0.5, 0.2]})
        assert r_high["final_cell_count"] > r_low["final_cell_count"]

    def test_empty_inputs_default(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert len(result["stage_populations"]) == 4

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
        assert result["model_id"] == "QSM-516"
