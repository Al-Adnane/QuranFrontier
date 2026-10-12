#!/usr/bin/env python3
"""Tests for Miras Inheritance Mechanism (QSM-071)."""

import pytest
from research.science.unclassified.miras_inheritance_mechanism.miras_inheritance_mechanism import MirasInheritanceMechanism


class TestMirasInheritanceMechanism:

    @pytest.fixture
    def model(self):
        return MirasInheritanceMechanism()

    def test_initialization(self, model):
        assert model.model_id == "QSM-071"
        assert model.name is not None
        assert model.framework is not None
        assert model.islamic_source is not None

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert isinstance(structures, list)
        assert len(structures) > 0

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert isinstance(equations, list)
        assert len(equations) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"estate": 100.0, "heirs": [{"relation": "daughter", "count": 1}]})
        assert "allocations" in result
        assert "residue" in result
        assert "faraid_compliance" in result
        assert "gini_coefficient" in result

    def test_daughter_fard_then_radd(self, model):
        # Daughter's fard is 1/2; with radd (Hanafi) she receives full estate when sole heir
        result = model.compute({"estate": 100.0, "heirs": [{"relation": "daughter", "count": 1}]})
        # After radd: daughter receives full estate (fard 50 + radd 50 = 100)
        assert abs(result["allocations"]["daughter"] - 100.0) < 0.01

    def test_two_daughters_receive_full_estate_via_radd(self, model):
        # Two daughters: fard = 2/3; radd returns remainder so they get full estate
        result = model.compute({"estate": 90.0, "heirs": [{"relation": "daughter", "count": 2}]})
        assert abs(result["allocations"]["daughter"] - 90.0) < 0.01

    def test_mother_with_children_gets_sixth(self, model):
        result = model.compute({
            "estate": 60.0,
            "heirs": [{"relation": "mother", "count": 1}, {"relation": "son", "count": 1}],
        })
        assert abs(result["allocations"].get("mother", 0) - 10.0) < 0.01

    def test_total_allocated_not_exceed_estate(self, model):
        heirs = [
            {"relation": "spouse", "count": 1},
            {"relation": "daughter", "count": 2},
            {"relation": "mother", "count": 1},
            {"relation": "father", "count": 1},
        ]
        result = model.compute({"estate": 120000.0, "heirs": heirs})
        assert result["total_allocated"] <= result["estate"] + 1e-4

    def test_faraid_compliance(self, model):
        result = model.compute({"estate": 1000.0, "heirs": [{"relation": "son", "count": 2}]})
        assert result["faraid_compliance"] is True

    def test_allocations_non_negative(self, model):
        result = model.compute({"estate": 500.0, "heirs": [
            {"relation": "daughter", "count": 1},
            {"relation": "father", "count": 1},
        ]})
        for v in result["allocations"].values():
            assert v >= 0

    def test_compute_empty_inputs(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert result["faraid_compliance"] is True

    def test_awl_applied_flag(self, model):
        # Multiple fixed-share heirs may trigger 'awl
        result = model.compute({"estate": 100.0, "heirs": [
            {"relation": "spouse", "count": 1},
            {"relation": "daughter", "count": 2},
            {"relation": "mother", "count": 1},
        ]})
        assert isinstance(result["awl_applied"], bool)

    def test_gini_coefficient_range(self, model):
        result = model.compute({"estate": 100.0, "heirs": [
            {"relation": "son", "count": 1},
            {"relation": "daughter", "count": 1},
        ]})
        assert 0.0 <= result["gini_coefficient"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_son_daughter_asabah_double_share(self, model):
        # Son receives double daughter's share
        result = model.compute({"estate": 90.0, "heirs": [
            {"relation": "son", "count": 1},
            {"relation": "daughter", "count": 1},
        ]})
        son_share = result["allocations"].get("son", 0)
        dau_share = result["allocations"].get("daughter", 0)
        assert abs(son_share - 2 * dau_share) < 0.01

    def test_verse_reference_present(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "4:11" in result["verse_reference"]
