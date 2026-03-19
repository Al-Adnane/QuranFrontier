#!/usr/bin/env python3
"""Tests for AlHamidPraiseResonance (QSM-598)."""
import math
import pytest
from science.al_hamid_praise_resonance.al_hamid_praise_resonance import AlHamidPraiseResonance


class TestAlHamidPraiseResonance:

    @pytest.fixture
    def model(self):
        return AlHamidPraiseResonance()

    def test_initialization(self, model):
        assert model.model_id == "QSM-598"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"k": 1.0, "m": 1.0, "b": 0.1})
        for key in ("omega_0", "amplitude", "quality_factor", "is_at_resonance"):
            assert key in result

    def test_omega_0_formula(self, model):
        result = model.compute({"k": 4.0, "m": 1.0})
        assert abs(result["omega_0"] - 2.0) < 1e-10

    def test_resonance_max_amplitude(self, model):
        r_res = model.compute({"k": 1.0, "m": 1.0, "b": 0.1})
        r_off = model.compute({"k": 1.0, "m": 1.0, "b": 0.1, "omega": 5.0})
        assert r_res["amplitude"] > r_off["amplitude"]

    def test_is_at_resonance_flag(self, model):
        result = model.compute({"k": 1.0, "m": 1.0, "b": 0.1})
        assert result["is_at_resonance"] is True

    def test_off_resonance_flag(self, model):
        result = model.compute({"k": 1.0, "m": 1.0, "b": 0.1, "omega": 10.0})
        assert result["is_at_resonance"] is False

    def test_quality_factor_positive(self, model):
        result = model.compute({"k": 1.0, "m": 1.0, "b": 0.1})
        assert result["quality_factor"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
