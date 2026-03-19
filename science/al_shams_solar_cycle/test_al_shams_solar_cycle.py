#!/usr/bin/env python3
"""Tests for AlShamsSolarCycle (QSM-391)."""
import pytest
from science.al_shams_solar_cycle.al_shams_solar_cycle import AlShamsSolarCycle


class TestAlShamsSolarCycle:

    @pytest.fixture
    def model(self):
        return AlShamsSolarCycle()

    def test_initialization(self, model):
        assert model.model_id == "QSM-391"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("sunspot" in s.lower() or "solar" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"t_values": [0.0, 5.5, 11.0], "period": 11.0})
        for key in ("sunspot_numbers", "cycle_period", "solar_max", "shams_score"):
            assert key in result

    def test_zero_at_t0(self, model):
        result = model.compute({"t_values": [0.0], "period": 11.0, "amplitude": 200.0})
        assert result["sunspot_numbers"][0] == 0.0

    def test_sunspot_nonnegative(self, model):
        result = model.compute({"t_values": [i * 0.5 for i in range(30)], "period": 11.0})
        assert all(v >= 0 for v in result["sunspot_numbers"])

    def test_cycle_period_preserved(self, model):
        result = model.compute({"period": 11.0})
        assert result["cycle_period"] == 11.0

    def test_solar_max_positive(self, model):
        result = model.compute({"amplitude": 150.0, "period": 11.0,
                                "t_values": [i * 0.25 for i in range(45)]})
        assert result["solar_max"] > 0

    def test_shams_score_range(self, model):
        result = model.compute({"amplitude": 200.0})
        assert 0.0 <= result["shams_score"] <= 1.0

    def test_higher_amplitude_higher_max(self, model):
        t = [i * 0.5 for i in range(25)]
        r_low = model.compute({"t_values": t, "amplitude": 50.0})
        r_high = model.compute({"t_values": t, "amplitude": 300.0})
        assert r_high["solar_max"] > r_low["solar_max"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-391"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "91" in model.islamic_source
