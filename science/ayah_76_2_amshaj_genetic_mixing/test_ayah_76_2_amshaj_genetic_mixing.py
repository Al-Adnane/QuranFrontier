#!/usr/bin/env python3
"""Tests for Ayah762AmshajGeneticMixing (QSM-824)."""
import pytest
from science.ayah_76_2_amshaj_genetic_mixing.ayah_76_2_amshaj_genetic_mixing import Ayah762AmshajGeneticMixing


class TestAyah762AmshajGeneticMixing:

    @pytest.fixture
    def model(self):
        return Ayah762AmshajGeneticMixing()

    def test_initialization(self, model):
        assert model.model_id == "QSM-824"

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"allele_freq_A": 0.6})
        for key in ("genotype_frequencies", "heterozygosity", "mixing_index", "amshaj_verified"):
            assert key in result

    def test_hardy_weinberg_sum(self, model):
        result = model.compute({"allele_freq_A": 0.7})
        gf = result["genotype_frequencies"]
        assert abs(gf["AA"] + gf["Aa"] + gf["aa"] - 1.0) < 1e-6

    def test_amshaj_verified(self, model):
        result = model.compute({"allele_freq_A": 0.5})
        assert result["amshaj_verified"] is True

    def test_heterozygosity_max_at_half(self, model):
        r1 = model.compute({"allele_freq_A": 0.5})
        r2 = model.compute({"allele_freq_A": 0.9})
        assert r1["heterozygosity"] > r2["heterozygosity"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الإنسان" in model.islamic_source
