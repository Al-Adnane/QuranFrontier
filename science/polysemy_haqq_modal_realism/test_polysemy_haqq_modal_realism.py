#!/usr/bin/env python3
"""Tests for PolysemyHaqqModalRealism (QSM-736)."""
import pytest
from science.polysemy_haqq_modal_realism.polysemy_haqq_modal_realism import (
    PolysemyHaqqModalRealism,
)


class TestPolysemyHaqqModalRealism:

    @pytest.fixture
    def model(self):
        return PolysemyHaqqModalRealism()

    def test_initialization(self, model):
        assert model.model_id == "QSM-736"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الإسراء" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("modal" in s.lower() or "world" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"context": "existential", "polarity": "affirm"})
        for key in ("haqq_sense", "truth_type", "modal_operator", "stability_score"):
            assert key in result

    def test_existential_stability_one(self, model):
        result = model.compute({"context": "existential", "polarity": "affirm"})
        assert result["stability_score"] == 1.0

    def test_negate_stability_zero(self, model):
        result = model.compute({"context": "existential", "polarity": "negate"})
        assert result["stability_score"] == 0.0

    def test_deontic_obl_operator(self, model):
        result = model.compute({"context": "deontic", "polarity": "affirm"})
        assert result["modal_operator"] == "OBL"

    def test_theological_neces(self, model):
        result = model.compute({"context": "theological", "polarity": "affirm"})
        assert result["modal_operator"] == "NECES"

    def test_stability_range(self, model):
        for ctx in ["existential", "deontic", "legal", "theological"]:
            result = model.compute({"context": ctx, "polarity": "affirm"})
            assert 0.0 <= result["stability_score"] <= 1.0

    def test_legal_perm_operator(self, model):
        result = model.compute({"context": "legal", "polarity": "affirm"})
        assert result["modal_operator"] == "PERM"

    def test_haqq_sense_is_string(self, model):
        result = model.compute({"context": "deontic"})
        assert isinstance(result["haqq_sense"], str)

    def test_truth_type_is_string(self, model):
        result = model.compute({"context": "legal"})
        assert isinstance(result["truth_type"], str)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
