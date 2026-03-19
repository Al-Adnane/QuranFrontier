#!/usr/bin/env python3
"""Tests for MorphoFormVIIIReflexiveEffort (QSM-767)."""
import pytest
from science.morpho_form_viii_reflexive_effort.morpho_form_viii_reflexive_effort import (
    MorphoFormVIIIReflexiveEffort,
)


class TestMorphoFormVIIIReflexiveEffort:

    @pytest.fixture
    def model(self):
        return MorphoFormVIIIReflexiveEffort()

    def test_initialization(self, model):
        assert model.model_id == "QSM-767"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"base_verb": "earn", "beneficiary": "zayd", "effort_level": 0.5})
        for key in ("form_viii_meaning", "reflexive_benefit", "acquisition", "effort_cost"):
            assert key in result

    def test_reflexive_benefit_always_true(self, model):
        for verb in ("earn", "speak", "run"):
            result = model.compute({"base_verb": verb, "beneficiary": "self", "effort_level": 0.5})
            assert result["reflexive_benefit"] is True

    def test_acquisition_earn(self, model):
        result = model.compute({"base_verb": "earn", "beneficiary": "zayd", "effort_level": 0.8})
        assert result["acquisition"] is True

    def test_non_acquisition_verb(self, model):
        result = model.compute({"base_verb": "speak", "beneficiary": "ali", "effort_level": 0.3})
        assert result["acquisition"] is False

    def test_effort_cost_formula(self, model):
        result = model.compute({"base_verb": "work", "beneficiary": "x", "effort_level": 0.8})
        assert abs(result["effort_cost"] - 0.4) < 1e-9

    def test_effort_level_clamped(self, model):
        result = model.compute({"base_verb": "run", "beneficiary": "x", "effort_level": 5.0})
        assert result["effort_cost"] == 0.5

    def test_zero_effort(self, model):
        result = model.compute({"base_verb": "rest", "beneficiary": "x", "effort_level": 0.0})
        assert result["effort_cost"] == 0.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0
