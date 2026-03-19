#!/usr/bin/env python3
"""Tests for MorphoTransitivityTaDiyaShift (QSM-771)."""
import pytest
from science.morpho_transitivity_ta_diya_shift.morpho_transitivity_ta_diya_shift import (
    MorphoTransitivityTaDiyaShift,
)


class TestMorphoTransitivityTaDiyaShift:

    @pytest.fixture
    def model(self):
        return MorphoTransitivityTaDiyaShift()

    def test_initialization(self, model):
        assert model.model_id == "QSM-771"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"base_transitivity": "intransitive", "causative_particle": "أ", "new_object": "x"})
        for key in ("new_transitivity", "valency_change", "new_argument_role", "causal_chain_length"):
            assert key in result

    def test_intrans_to_trans(self, model):
        result = model.compute({"base_transitivity": "intransitive", "causative_particle": "أ", "new_object": "x"})
        assert result["new_transitivity"] == "transitive"
        assert result["valency_change"] == 1

    def test_trans_to_ditrans(self, model):
        result = model.compute({"base_transitivity": "transitive", "causative_particle": "فعّل", "new_object": "y"})
        assert result["new_transitivity"] == "ditransitive"
        assert result["valency_change"] == 1

    def test_causal_chain_length(self, model):
        result = model.compute({"base_transitivity": "intransitive", "causative_particle": "أ", "new_object": "x"})
        assert result["causal_chain_length"] == 2

    def test_new_argument_role_patient(self, model):
        result = model.compute({"base_transitivity": "intransitive", "causative_particle": "أ", "new_object": "x"})
        assert result["new_argument_role"] == "patient"

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0
