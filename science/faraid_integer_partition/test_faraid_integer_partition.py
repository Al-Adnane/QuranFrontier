#!/usr/bin/env python3
"""Tests for FaraidIntegerPartition (QSM-228)."""
import pytest
from science.faraid_integer_partition.faraid_integer_partition import FaraidIntegerPartition


class TestFaraidIntegerPartition:

    @pytest.fixture
    def model(self):
        return FaraidIntegerPartition()

    def test_initialization(self, model):
        assert model.model_id == "QSM-228"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        src = model.islamic_source
        assert "4:11" in src or "faraid" in src.lower()

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("share" in s.lower() or "partition" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"estate": 100.0, "heirs": {"mother": 1}})
        for key in ("shares", "total_distributed", "remainder", "valid_partition", "faraid_score"):
            assert key in result

    def test_valid_partition(self, model):
        result = model.compute({"estate": 100.0, "heirs": {"mother": 1, "daughter": 1}})
        assert result["valid_partition"] is True

    def test_shares_non_negative(self, model):
        result = model.compute({"estate": 100.0, "heirs": {"spouse": 1, "daughter": 2}})
        for v in result["shares"].values():
            assert v >= 0.0

    def test_total_distributed_leq_estate(self, model):
        result = model.compute({"estate": 120.0, "heirs": {"mother": 1, "father": 1}})
        assert result["total_distributed"] <= 120.0 + 1e-6

    def test_faraid_score_range(self, model):
        result = model.compute({"estate": 100.0, "heirs": {"mother": 1}})
        assert 0.0 <= result["faraid_score"] <= 1.0

    def test_multiple_daughters_split(self, model):
        result = model.compute({"estate": 120.0, "heirs": {"daughter": 3}})
        # 3 daughters should each get equal share
        daughter_shares = [v for k, v in result["shares"].items() if "daughter" in k]
        assert len(daughter_shares) == 3
        assert abs(daughter_shares[0] - daughter_shares[1]) < 1e-4

    def test_aul_applied_when_overflow(self, model):
        # spouse(1/4) + daughter(2/3) + mother(1/6) + father(1/6) > 1
        result = model.compute({
            "estate": 120.0,
            "heirs": {"spouse": 1, "daughter": 1, "mother": 1, "father": 1}
        })
        assert result["valid_partition"] is True
        assert result["total_distributed"] <= 120.0 + 1e-4

    def test_remainder_calculation(self, model):
        result = model.compute({"estate": 100.0, "heirs": {"mother": 1}})
        expected_remainder = round(100.0 - result["total_distributed"], 4)
        assert abs(result["remainder"] - expected_remainder) < 1e-3

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
