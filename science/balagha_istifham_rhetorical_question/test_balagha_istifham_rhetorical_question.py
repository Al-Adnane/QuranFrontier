#!/usr/bin/env python3
"""Tests for BalaghaIstifhamRhetoricalQuestion (QSM-792)."""
import pytest
from science.balagha_istifham_rhetorical_question.balagha_istifham_rhetorical_question import (
    BalaghaIstifhamRhetoricalQuestion,
)


class TestBalaghaIstifhamRhetoricalQuestion:

    @pytest.fixture
    def model(self):
        return BalaghaIstifhamRhetoricalQuestion()

    def test_initialization(self, model):
        assert model.model_id == "QSM-792"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الاستفهام" in model.islamic_source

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
        result = model.compute({"question_particle": "hal", "intended_illocution": "assertion"})
        for key in ("literal_reading", "actual_function", "force_multiplier", "presupposition"):
            assert key in result

    def test_literal_reading_always_false(self, model):
        for il in ("assertion", "rebuke", "amazement", "command"):
            result = model.compute({"intended_illocution": il})
            assert result["literal_reading"] is False

    def test_force_multiplier_is_1_5(self, model):
        result = model.compute({})
        assert result["force_multiplier"] == 1.5

    def test_actual_function_nonempty(self, model):
        for il in ("assertion", "rebuke", "amazement", "command"):
            result = model.compute({"intended_illocution": il})
            assert bool(result["actual_function"])

    def test_presupposition_nonempty(self, model):
        for p in ("hal", "a", "ma", "man", "kayf"):
            result = model.compute({"question_particle": p})
            assert bool(result["presupposition"])

    def test_invalid_particle_defaults(self, model):
        result = model.compute({"question_particle": "xyz"})
        assert isinstance(result, dict)

    def test_rebuke_illocution(self, model):
        result = model.compute({"intended_illocution": "rebuke"})
        assert "rebuke" in result["actual_function"] or "reproach" in result["actual_function"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
