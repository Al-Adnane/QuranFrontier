#!/usr/bin/env python3
"""Tests for QiraatConsonantMetathesis (QSM-714)."""
import pytest
from science.qiraat_consonant_metathesis.qiraat_consonant_metathesis import (
    QiraatConsonantMetathesis,
)


class TestQiraatConsonantMetathesis:

    @pytest.fixture
    def model(self):
        return QiraatConsonantMetathesis()

    def test_initialization(self, model):
        assert model.model_id == "QSM-714"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "قلب" in model.islamic_source or "مصيطر" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("permutation" in s.lower() or "Permutation" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"base_form": "abc", "metathesis_form": "bac", "positions": [1, 0, 2]})
        for key in ("permutation", "orbit_size", "invariant_features", "semantic_preserved"):
            assert key in result

    def test_orbit_size_distinct_chars(self, model):
        result = model.compute({"base_form": "abc", "metathesis_form": "bac", "positions": [1, 0, 2]})
        assert result["orbit_size"] == 6

    def test_orbit_size_repeated_chars(self, model):
        result = model.compute({"base_form": "aa", "metathesis_form": "aa", "positions": [1, 0]})
        assert result["orbit_size"] == 1

    def test_orbit_size_positive(self, model):
        result = model.compute({"base_form": "sad", "metathesis_form": "das", "positions": [2, 0, 1]})
        assert result["orbit_size"] > 0

    def test_semantic_preserved_same_set(self, model):
        result = model.compute({"base_form": "sad", "metathesis_form": "dsa", "positions": [2, 0, 1]})
        assert result["semantic_preserved"] is True

    def test_semantic_not_preserved_different_set(self, model):
        result = model.compute({"base_form": "sad", "metathesis_form": "xyz", "positions": [2, 0, 1]})
        assert result["semantic_preserved"] is False

    def test_invariant_features_list(self, model):
        result = model.compute({"base_form": "abc", "metathesis_form": "axy", "positions": [0, 1, 2]})
        assert isinstance(result["invariant_features"], list)
        assert "a" in result["invariant_features"]

    def test_permutation_list(self, model):
        result = model.compute({"base_form": "ab", "metathesis_form": "ba", "positions": [1, 0]})
        assert isinstance(result["permutation"], list)
        assert result["permutation"] == [1, 0]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
