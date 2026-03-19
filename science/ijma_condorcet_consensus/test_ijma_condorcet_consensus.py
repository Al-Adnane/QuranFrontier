#!/usr/bin/env python3
"""Tests for IjmaCondorcetConsensus (QSM-242)."""
import math
import pytest
from science.ijma_condorcet_consensus.ijma_condorcet_consensus import IjmaCondorcetConsensus


class TestIjmaCondorcetConsensus:

    @pytest.fixture
    def model(self):
        return IjmaCondorcetConsensus()

    def test_initialization(self, model):
        assert model.model_id == "QSM-242"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Condorcet" in s or "C(n,k)" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_scholars": 11, "individual_accuracy": 0.7, "n_opinions": 2})
        for key in ("group_accuracy", "condorcet_probability", "consensus_threshold",
                    "unanimity_prob", "ijma_score"):
            assert key in result

    def test_group_beats_individual(self, model):
        result = model.compute({"n_scholars": 11, "individual_accuracy": 0.7})
        assert result["group_accuracy"] > 0.7

    def test_larger_group_higher_accuracy(self, model):
        r_small = model.compute({"n_scholars": 5, "individual_accuracy": 0.7})
        r_large = model.compute({"n_scholars": 21, "individual_accuracy": 0.7})
        assert r_large["group_accuracy"] > r_small["group_accuracy"]

    def test_fifty_fifty_accuracy(self, model):
        result = model.compute({"n_scholars": 11, "individual_accuracy": 0.5})
        assert abs(result["group_accuracy"] - 0.5) < 0.05

    def test_ijma_score_range(self, model):
        result = model.compute({"n_scholars": 11, "individual_accuracy": 0.7})
        assert 0.0 <= result["ijma_score"] < 1.0

    def test_consensus_threshold(self, model):
        result = model.compute({"n_scholars": 11, "individual_accuracy": 0.7})
        assert result["consensus_threshold"] == 6

    def test_unanimity_prob_formula(self, model):
        result = model.compute({"n_scholars": 3, "individual_accuracy": 0.8})
        expected = 0.8 ** 3
        assert abs(result["unanimity_prob"] - expected) < 1e-9

    def test_islamic_source(self, model):
        assert "ummah" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)
