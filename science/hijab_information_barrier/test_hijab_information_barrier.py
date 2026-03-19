#!/usr/bin/env python3
"""Tests for HijabInformationBarrier (QSM-551)."""
import pytest
from science.hijab_information_barrier.hijab_information_barrier import HijabInformationBarrier


class TestHijabInformationBarrier:

    @pytest.fixture
    def model(self):
        return HijabInformationBarrier()

    def test_initialization(self, model):
        assert model.model_id == "QSM-551"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("one-way" in s.lower() or "One-way" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"message": "test", "output_bits": 32})
        for key in ("hash_value", "preimage_hardness", "avalanche_score",
                    "collision_bound", "one_way_score"):
            assert key in result

    def test_hash_deterministic(self, model):
        r1 = model.compute({"message": "bismillah", "output_bits": 32})
        r2 = model.compute({"message": "bismillah", "output_bits": 32})
        assert r1["hash_value"] == r2["hash_value"]

    def test_one_way_score_range(self, model):
        result = model.compute({"message": "test", "output_bits": 32})
        assert 0.0 <= result["one_way_score"] <= 1.0

    def test_preimage_hardness_positive(self, model):
        result = model.compute({"output_bits": 64})
        assert result["preimage_hardness"] > 0

    def test_collision_bound_less_than_one(self, model):
        result = model.compute({"output_bits": 32})
        assert result["collision_bound"] < 1.0

    def test_larger_bits_smaller_collision_bound(self, model):
        r32 = model.compute({"output_bits": 32})
        r64 = model.compute({"output_bits": 64})
        assert r64["collision_bound"] < r32["collision_bound"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
