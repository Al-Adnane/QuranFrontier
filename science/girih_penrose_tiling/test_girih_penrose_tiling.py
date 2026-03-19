#!/usr/bin/env python3
"""Tests for GirihPenroseTiling (QSM-226)."""
import math
import pytest
from science.girih_penrose_tiling.girih_penrose_tiling import GirihPenroseTiling


class TestGirihPenroseTiling:

    @pytest.fixture
    def model(self):
        return GirihPenroseTiling()

    def test_initialization(self, model):
        assert model.model_id == "QSM-226"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        src = model.islamic_source.lower()
        assert "girih" in src or "darb" in src

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("τ" in s or "golden" in s.lower() or "1.618" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_iterations": 2, "initial_tile": "pentagon"})
        for key in ("n_tiles", "tile_counts", "inflation_ratio",
                    "golden_ratio_approx", "girih_score"):
            assert key in result

    def test_tiles_increase_with_iterations(self, model):
        r1 = model.compute({"n_iterations": 1, "initial_tile": "pentagon"})
        r3 = model.compute({"n_iterations": 3, "initial_tile": "pentagon"})
        assert r3["n_tiles"] > r1["n_tiles"]

    def test_girih_score_range(self, model):
        result = model.compute({"n_iterations": 3})
        assert 0.0 < result["girih_score"] <= 1.0

    def test_tile_counts_dict(self, model):
        result = model.compute({"n_iterations": 2, "initial_tile": "pentagon"})
        assert isinstance(result["tile_counts"], dict)
        assert len(result["tile_counts"]) > 0

    def test_golden_ratio_constant(self, model):
        assert abs(model._TAU - 1.618033988) < 1e-6

    def test_single_iteration_pentagon(self, model):
        result = model.compute({"n_iterations": 1, "initial_tile": "pentagon"})
        # pentagon → 1 pentagon + 5 diamond + 5 boat = 11 tiles
        assert result["n_tiles"] == 11

    def test_invalid_tile_defaults_to_pentagon(self, model):
        result = model.compute({"n_iterations": 1, "initial_tile": "nonexistent"})
        assert result["n_tiles"] > 1

    def test_inflation_ratio_positive(self, model):
        result = model.compute({"n_iterations": 2, "initial_tile": "pentagon"})
        assert result["inflation_ratio"] > 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
