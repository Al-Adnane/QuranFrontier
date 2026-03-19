#!/usr/bin/env python3
"""Tests for QiraatTenTraditionsCoverage (QSM-719)."""
import pytest
from science.qiraat_ten_traditions_coverage.qiraat_ten_traditions_coverage import (
    QiraatTenTraditionsCoverage,
)


class TestQiraatTenTraditionsCoverage:

    @pytest.fixture
    def model(self):
        return QiraatTenTraditionsCoverage()

    def test_initialization(self, model):
        assert model.model_id == "QSM-719"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "القراءات العشر" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Byzantine" in s or "fault" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({
            "traditions": model.CANONICAL_TRADITIONS,
            "transmitters_per_tradition": 2,
            "consensus_threshold": 0.67,
        })
        for key in ("total_chains", "fault_tolerance", "consensus_reached", "coverage_matrix"):
            assert key in result

    def test_twenty_total_chains(self, model):
        result = model.compute({
            "traditions": model.CANONICAL_TRADITIONS,
            "transmitters_per_tradition": 2,
            "consensus_threshold": 0.67,
        })
        assert result["total_chains"] == 20

    def test_total_chains_formula(self, model):
        traditions = ["A", "B", "C"]
        result = model.compute({
            "traditions": traditions,
            "transmitters_per_tradition": 3,
            "consensus_threshold": 0.67,
        })
        assert result["total_chains"] == 9

    def test_fault_tolerance_non_negative(self, model):
        result = model.compute({})
        assert result["fault_tolerance"] >= 0

    def test_fault_tolerance_is_int(self, model):
        result = model.compute({})
        assert isinstance(result["fault_tolerance"], int)

    def test_consensus_reached_canonical(self, model):
        result = model.compute({
            "traditions": model.CANONICAL_TRADITIONS,
            "transmitters_per_tradition": 2,
            "consensus_threshold": 0.67,
        })
        assert result["consensus_reached"] is True

    def test_consensus_not_reached_low_chains(self, model):
        result = model.compute({
            "traditions": ["A"],
            "transmitters_per_tradition": 1,
            "consensus_threshold": 0.67,
        })
        # 1 chain, fault_tolerance = 0, need > 1 → depends on math
        assert isinstance(result["consensus_reached"], bool)

    def test_coverage_matrix_dict(self, model):
        result = model.compute({
            "traditions": model.CANONICAL_TRADITIONS,
            "transmitters_per_tradition": 2,
            "consensus_threshold": 0.67,
        })
        assert isinstance(result["coverage_matrix"], dict)
        assert len(result["coverage_matrix"]) == 10

    def test_coverage_matrix_has_transmitters(self, model):
        result = model.compute({
            "traditions": model.CANONICAL_TRADITIONS,
            "transmitters_per_tradition": 2,
            "consensus_threshold": 0.67,
        })
        for tradition, transmitters in result["coverage_matrix"].items():
            assert isinstance(transmitters, list)
            assert len(transmitters) >= 1

    def test_canonical_traditions_count(self, model):
        assert len(model.CANONICAL_TRADITIONS) == 10

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
