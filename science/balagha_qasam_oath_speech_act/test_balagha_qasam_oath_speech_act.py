#!/usr/bin/env python3
"""Tests for BalaghaQasamOathSpeechAct (QSM-790)."""
import pytest
from science.balagha_qasam_oath_speech_act.balagha_qasam_oath_speech_act import (
    BalaghaQasamOathSpeechAct,
)


class TestBalaghaQasamOathSpeechAct:

    @pytest.fixture
    def model(self):
        return BalaghaQasamOathSpeechAct()

    def test_initialization(self, model):
        assert model.model_id == "QSM-790"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "القسم" in model.islamic_source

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
        result = model.compute({"muqsam_bihi_sacredness": 0.8})
        for key in ("commitment_strength", "divine_emphasis", "logical_consequence", "illocutionary_force"):
            assert key in result

    def test_divine_sacredness_emphasis_true(self, model):
        result = model.compute({"muqsam_bihi_sacredness": 1.0})
        assert result["divine_emphasis"] is True

    def test_low_sacredness_no_divine_emphasis(self, model):
        result = model.compute({"muqsam_bihi_sacredness": 0.3})
        assert result["divine_emphasis"] is False

    def test_commitment_strength_equals_sacredness(self, model):
        result = model.compute({"muqsam_bihi_sacredness": 0.8})
        assert abs(result["commitment_strength"] - 0.8) < 1e-6

    def test_commitment_strength_clamped(self, model):
        result = model.compute({"muqsam_bihi_sacredness": 1.5})
        assert result["commitment_strength"] <= 1.0

    def test_negative_polarity_logical_consequence(self, model):
        result = model.compute({"jawab_al_qasam": "X", "polarity": "negative"})
        assert "NOT" in result["logical_consequence"]

    def test_positive_polarity_logical_consequence(self, model):
        result = model.compute({"jawab_al_qasam": "X", "polarity": "positive"})
        assert "NOT" not in result["logical_consequence"]

    def test_illocutionary_force_nonempty(self, model):
        result = model.compute({})
        assert bool(result["illocutionary_force"])

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
