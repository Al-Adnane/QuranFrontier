#!/usr/bin/env python3
"""Tests for GhibahInformationDiffusion (QSM-444)."""
import pytest
from science.ghibah_information_diffusion.ghibah_information_diffusion import GhibahInformationDiffusion


class TestGhibahInformationDiffusion:

    @pytest.fixture
    def model(self):
        return GhibahInformationDiffusion()

    def test_initialization(self, model):
        assert model.model_id == "QSM-444"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("rumor" in s.lower() or "spreader" in s.lower() or "SIR" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_nodes": 30, "initial_spreaders": 3,
                                 "spread_rate": 0.3, "forget_rate": 0.1, "n_steps": 20})
        for key in ("final_ignorant", "final_spreader", "final_stifler",
                    "diffusion_score", "ghibah_score"):
            assert key in result

    def test_counts_sum_to_n_nodes(self, model):
        n = 40
        result = model.compute({"n_nodes": n, "initial_spreaders": 3, "n_steps": 30})
        assert result["final_ignorant"] + result["final_spreader"] + result["final_stifler"] == n

    def test_no_spread(self, model):
        result = model.compute({"n_nodes": 20, "initial_spreaders": 2,
                                 "spread_rate": 0.0, "forget_rate": 0.0, "n_steps": 10})
        assert result["final_ignorant"] >= 18

    def test_ghibah_score_range(self, model):
        result = model.compute({"n_nodes": 30, "initial_spreaders": 3, "spread_rate": 0.5})
        assert 0.0 <= result["ghibah_score"] <= 1.0

    def test_high_spread_more_diffusion(self, model):
        r1 = model.compute({"n_nodes": 50, "initial_spreaders": 5,
                             "spread_rate": 0.9, "n_steps": 100, "seed": 1})
        r2 = model.compute({"n_nodes": 50, "initial_spreaders": 5,
                             "spread_rate": 0.0, "n_steps": 100, "seed": 1})
        assert r1["final_ignorant"] <= r2["final_ignorant"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-444"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_diffusion_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["diffusion_score"] <= 1.0
