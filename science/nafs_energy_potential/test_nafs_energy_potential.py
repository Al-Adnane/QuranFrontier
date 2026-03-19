#!/usr/bin/env python3
"""Tests for NafsEnergyPotential (QSM-564)."""
import pytest
from science.nafs_energy_potential.nafs_energy_potential import NafsEnergyPotential


class TestNafsEnergyPotential:

    @pytest.fixture
    def model(self):
        return NafsEnergyPotential()

    def test_initialization(self, model):
        assert model.model_id == "QSM-564"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("minima" in s.lower() or "V(x)" in s for s in structs)

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        r = model.compute({})
        for k in ("minima", "v_at_minima", "v_current", "nafs_score", "n_minima"):
            assert k in r

    def test_two_minima_found(self, model):
        r = model.compute({"epsilon": 0.05})
        assert r["n_minima"] >= 2

    def test_nafs_score_range(self, model):
        r = model.compute({"epsilon": 0.1, "x_current": 0.5})
        assert 0.0 <= r["nafs_score"] <= 1.0

    def test_minima_near_pm_one(self, model):
        r = model.compute({"epsilon": 0.0})
        if len(r["minima"]) >= 2:
            assert abs(r["minima"][0] - (-1.0)) < 0.2
            assert abs(r["minima"][-1] - 1.0) < 0.2

    def test_v_at_minima_list(self, model):
        r = model.compute({"epsilon": 0.05})
        assert len(r["v_at_minima"]) == len(r["minima"])

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
