#!/usr/bin/env python3
"""Tests for MutawatirAhadReliability (QSM-447)."""
import pytest
from science.mutawatir_ahad_reliability.mutawatir_ahad_reliability import MutawatirAhadReliability


class TestMutawatirAhadReliability:

    @pytest.fixture
    def model(self):
        return MutawatirAhadReliability()

    def test_initialization(self, model):
        assert model.model_id == "QSM-447"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Binomial" in s or "Byzantine" in s or "mutawatir" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_chains": 10, "individual_reliability": 0.9})
        for key in ("mutawatir_probability", "min_chains_for_mutawatir",
                    "reliability", "mutawatir_score"):
            assert key in result

    def test_perfect_reliability(self, model):
        result = model.compute({"n_chains": 5, "individual_reliability": 1.0})
        assert abs(result["mutawatir_probability"] - 1.0) < 1e-9

    def test_more_chains_higher_reliability(self, model):
        r1 = model.compute({"n_chains": 3, "individual_reliability": 0.8})
        r2 = model.compute({"n_chains": 20, "individual_reliability": 0.8})
        assert r2["mutawatir_probability"] >= r1["mutawatir_probability"]

    def test_mutawatir_score_range(self, model):
        result = model.compute({"n_chains": 7, "individual_reliability": 0.85})
        assert 0.0 <= result["mutawatir_score"] <= 1.0

    def test_single_chain_low_reliability(self, model):
        result = model.compute({"n_chains": 1, "individual_reliability": 0.7})
        # With 1 chain, need ceil(2/3) = 1 correct
        assert abs(result["mutawatir_probability"] - 0.7) < 1e-9

    def test_min_chains_positive(self, model):
        result = model.compute({"n_chains": 5, "individual_reliability": 0.9})
        assert result["min_chains_for_mutawatir"] >= 1

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-447"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Hadith" in model.islamic_source
