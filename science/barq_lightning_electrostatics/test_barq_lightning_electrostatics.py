#!/usr/bin/env python3
"""Tests for BarqLightningElectrostatics (QSM-628)."""
import pytest
from science.barq_lightning_electrostatics.barq_lightning_electrostatics import BarqLightningElectrostatics


class TestBarqLightningElectrostatics:

    @pytest.fixture
    def model(self):
        return BarqLightningElectrostatics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-628"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("breakdown" in s.lower() or "Ohm" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"voltage_V": 1e8, "capacitance_F": 1.0})
        for key in ("charge_C", "energy_J", "peak_power_W"):
            assert key in result

    def test_charge_positive(self, model):
        Q = model.charge_from_capacitance(1e-6, 1e6)
        assert Q > 0

    def test_energy_positive(self, model):
        U = model.energy_stored(1e-6, 1e6)
        assert U > 0

    def test_breakdown_above_threshold(self, model):
        assert model.is_breakdown(4e6) is True

    def test_no_breakdown_below_threshold(self, model):
        assert model.is_breakdown(1e6) is False

    def test_peak_power_formula(self, model):
        P = model.peak_power(100.0, 10.0)
        assert abs(P - 100000.0) < 1e-6

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
