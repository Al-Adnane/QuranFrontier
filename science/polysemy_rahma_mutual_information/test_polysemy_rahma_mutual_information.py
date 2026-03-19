#!/usr/bin/env python3
"""Tests for PolysemyRahmaMutualInformation (QSM-728)."""
import pytest
from science.polysemy_rahma_mutual_information.polysemy_rahma_mutual_information import (
    PolysemyRahmaMutualInformation,
)


class TestPolysemyRahmaMutualInformation:

    @pytest.fixture
    def model(self):
        return PolysemyRahmaMutualInformation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-728"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الفاتحة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("mutual" in s.lower() or "information" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"collocates": ["grace"], "grammatical_form": "rahmaan"})
        for key in ("primary_meaning", "semantic_field", "mutual_info_score", "rahma_intensity"):
            assert key in result

    def test_rahmaan_max_intensity(self, model):
        result = model.compute({"grammatical_form": "rahmaan"})
        assert result["rahma_intensity"] == 1.0

    def test_raheem_intensity(self, model):
        result = model.compute({"grammatical_form": "raheem"})
        assert result["rahma_intensity"] == 0.85

    def test_raheem_less_than_rahmaan(self, model):
        r1 = model.compute({"grammatical_form": "rahmaan"})
        r2 = model.compute({"grammatical_form": "raheem"})
        assert r2["rahma_intensity"] < r1["rahma_intensity"]

    def test_womb_collocate_field(self, model):
        result = model.compute({"collocates": ["womb", "birth"], "grammatical_form": "rahima"})
        assert result["semantic_field"] == "womb_kinship"

    def test_mutual_info_range(self, model):
        result = model.compute({"collocates": ["grace", "forgiveness"], "grammatical_form": "rahmaan"})
        assert 0.0 <= result["mutual_info_score"] <= 1.0

    def test_rahma_intensity_range(self, model):
        result = model.compute({"grammatical_form": "arham"})
        assert 0.0 <= result["rahma_intensity"] <= 1.0

    def test_primary_meaning_is_string(self, model):
        result = model.compute({})
        assert isinstance(result["primary_meaning"], str)
        assert len(result["primary_meaning"]) > 0

    def test_semantic_field_is_string(self, model):
        result = model.compute({})
        assert isinstance(result["semantic_field"], str)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
