#!/usr/bin/env python3
"""Tests for MuqattaatKolmogorov (QSM-224)."""
import pytest
from science.muqattaat_kolmogorov.muqattaat_kolmogorov import MuqattaatKolmogorov


class TestMuqattaatKolmogorov:

    @pytest.fixture
    def model(self):
        return MuqattaatKolmogorov()

    def test_initialization(self, model):
        assert model.model_id == "QSM-224"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "uqatta" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Kolmogorov" in s or "complex" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"letter_sequence": ["\u0627", "\u0644", "\u0645"]})
        for key in ("sequence_length", "unique_letters", "compression_ratio",
                    "kolmogorov_estimate", "muqattaat_score"):
            assert key in result

    def test_default_alif_lam_mim(self, model):
        result = model.compute({})
        assert result["sequence_length"] == 3
        assert result["unique_letters"] == 3

    def test_repeated_sequence_high_compression(self, model):
        result = model.compute({"letter_sequence": ["a", "a", "a", "a", "a"]})
        assert result["compression_ratio"] < 1.0

    def test_unique_sequence_no_compression(self, model):
        result = model.compute({"letter_sequence": ["a", "b", "c", "d"]})
        assert result["compression_ratio"] == 1.0

    def test_muqattaat_score_range(self, model):
        result = model.compute({"letter_sequence": ["\u0627", "\u0644", "\u0645"]})
        assert 0.0 <= result["muqattaat_score"] <= 1.0

    def test_unique_higher_score_than_repeated(self, model):
        r_unique = model.compute({"letter_sequence": ["a", "b", "c", "d"]})
        r_repeat = model.compute({"letter_sequence": ["a", "a", "a", "a"]})
        assert r_unique["muqattaat_score"] >= r_repeat["muqattaat_score"]

    def test_kolmogorov_estimate_positive(self, model):
        result = model.compute({"letter_sequence": ["\u0627", "\u0644", "\u0645"]})
        assert result["kolmogorov_estimate"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
