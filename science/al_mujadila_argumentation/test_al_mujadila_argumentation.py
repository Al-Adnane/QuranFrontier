#!/usr/bin/env python3
"""Tests for AlMujadillaArgumentation (QSM-358)."""
import pytest
from science.al_mujadila_argumentation.al_mujadila_argumentation import AlMujadillaArgumentation


class TestAlMujadillaArgumentation:

    @pytest.fixture
    def model(self):
        return AlMujadillaArgumentation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-358"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("stable" in e for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({"arguments": ["a", "b"], "attacks": [["a", "b"]]})
        for key in ("stable_extension", "grounded_extension", "preferred_extension", "mujadila_score"):
            assert key in result

    def test_simple_attack_stable(self, model):
        # a attacks b: stable = {a}
        result = model.compute({"arguments": ["a", "b"], "attacks": [["a", "b"]]})
        assert "b" not in result["stable_extension"]
        assert "a" in result["stable_extension"]

    def test_mutual_attack(self, model):
        # a attacks b, b attacks a: two stable extensions {a} and {b}
        result = model.compute({"arguments": ["a", "b"], "attacks": [["a", "b"], ["b", "a"]]})
        # At least one of a or b is in stable, not both
        ext = result["stable_extension"]
        assert len(ext) == 1

    def test_mujadila_score_range(self, model):
        result = model.compute({"arguments": ["a", "b", "c"], "attacks": [["a", "b"]]})
        assert 0.0 <= result["mujadila_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-358"
