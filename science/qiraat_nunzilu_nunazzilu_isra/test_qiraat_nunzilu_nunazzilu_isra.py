#!/usr/bin/env python3
"""Tests for QiraatNunziluNunazzilulIsra (QSM-707)."""
import pytest
from science.qiraat_nunzilu_nunazzilu_isra.qiraat_nunzilu_nunazzilu_isra import (
    QiraatNunziluNunazzilulIsra,
)


class TestQiraatNunziluNunazzilulIsra:

    @pytest.fixture
    def model(self):
        return QiraatNunziluNunazzilulIsra()

    def test_initialization(self, model):
        assert model.model_id == "QSM-707"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الإسراء" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("gradual" in s.lower() or "Form" in s or "rate" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"form": "ii_gradual", "duration_years": 23.0, "total_verses": 6236})
        for key in ("verses_per_year", "aspect", "revelation_model", "completeness"):
            assert key in result

    def test_gradual_aspect(self, model):
        result = model.compute({"form": "ii_gradual"})
        assert result["aspect"] == "gradual"

    def test_instant_aspect(self, model):
        result = model.compute({"form": "iv_instant"})
        assert result["aspect"] == "instantaneous"

    def test_instant_higher_rate(self, model):
        r_grad = model.compute({"form": "ii_gradual", "total_verses": 6236})
        r_inst = model.compute({"form": "iv_instant", "total_verses": 6236})
        assert r_inst["verses_per_year"] > r_grad["verses_per_year"]

    def test_completeness_always_one(self, model):
        for form in ("ii_gradual", "iv_instant"):
            result = model.compute({"form": form})
            assert result["completeness"] == 1.0

    def test_gradual_rate_correct(self, model):
        result = model.compute({"form": "ii_gradual", "duration_years": 23.0, "total_verses": 6236})
        expected = 6236 / 23.0
        assert abs(result["verses_per_year"] - expected) < 0.1

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["aspect"] == "gradual"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
