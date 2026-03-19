#!/usr/bin/env python3
"""Tests for PolysemyNafsTopology (QSM-721)."""
import pytest
from science.polysemy_nafs_topology.polysemy_nafs_topology import PolysemyNafsTopology


class TestPolysemyNafsTopology:

    @pytest.fixture
    def model(self):
        return PolysemyNafsTopology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-721"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "الشمس" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Betti" in s or "betti" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"grammatical_position": "subject", "verse_context": ""})
        for key in ("primary_meaning", "secondary_meanings", "betti_number", "semantic_distance_matrix"):
            assert key in result

    def test_subject_yields_soul(self, model):
        result = model.compute({"grammatical_position": "subject"})
        assert result["primary_meaning"] == "soul"

    def test_object_yields_person(self, model):
        result = model.compute({"grammatical_position": "object"})
        assert result["primary_meaning"] == "person"

    def test_possessive_yields_self(self, model):
        result = model.compute({"grammatical_position": "possessive"})
        assert result["primary_meaning"] == "self"

    def test_betti_range(self, model):
        result = model.compute({"grammatical_position": "subject"})
        assert 1 <= result["betti_number"] <= 3

    def test_distance_matrix_shape(self, model):
        result = model.compute({})
        mat = result["semantic_distance_matrix"]
        assert len(mat) == 6
        assert all(len(row) == 6 for row in mat)

    def test_distance_diagonal_zero(self, model):
        result = model.compute({})
        mat = result["semantic_distance_matrix"]
        assert all(mat[i][i] == 0.0 for i in range(6))

    def test_secondary_meanings_is_list(self, model):
        result = model.compute({"grammatical_position": "subject"})
        assert isinstance(result["secondary_meanings"], list)

    def test_blood_keyword_adds_blood(self, model):
        result = model.compute({"verse_context": "blood flows", "grammatical_position": "subject"})
        assert "blood" in result["secondary_meanings"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
