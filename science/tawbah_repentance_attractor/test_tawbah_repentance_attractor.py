#!/usr/bin/env python3
"""Tests for TawbahRepentanceAttractor (QSM-552)."""
import pytest
from science.tawbah_repentance_attractor.tawbah_repentance_attractor import TawbahRepentanceAttractor


class TestTawbahRepentanceAttractor:

    @pytest.fixture
    def model(self):
        return TawbahRepentanceAttractor()

    def test_initialization(self, model):
        assert model.model_id == "QSM-552"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"x0": 2.0})
        for key in ("x_t", "distance_from_eq", "potential_initial",
                    "potential_final", "in_basin", "convergence_rate"):
            assert key in result

    def test_convergence(self, model):
        result = model.compute({"x0": 2.0, "x_tawbah": 0.0, "lam": 1.0, "t": 10.0})
        assert result["distance_from_eq"] < 0.01

    def test_potential_decreases(self, model):
        result = model.compute({"x0": 3.0, "t": 5.0})
        assert result["potential_final"] < result["potential_initial"]

    def test_in_basin(self, model):
        r = model.compute({"x0": 1.0, "basin_radius": 5.0})
        assert r["in_basin"] is True

    def test_out_of_basin(self, model):
        r = model.compute({"x0": 10.0, "basin_radius": 5.0})
        assert r["in_basin"] is False

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
