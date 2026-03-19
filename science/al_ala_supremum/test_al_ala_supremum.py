#!/usr/bin/env python3
"""Tests for AlAlaSupremum (QSM-387)."""
import pytest
from science.al_ala_supremum.al_ala_supremum import AlAlaSupremum


class TestAlAlaSupremum:

    @pytest.fixture
    def model(self):
        return AlAlaSupremum()

    def test_initialization(self, model):
        assert model.model_id == "QSM-387"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("supremum" in s.lower() or "sup" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"sets": [[1, 2, 3], [4, 5, 6]]})
        for key in ("suprema", "infima", "lub", "glb", "ala_score"):
            assert key in result

    def test_lub_is_global_max(self, model):
        result = model.compute({"sets": [[1, 5], [3, 10], [2, 7]]})
        assert result["lub"] == 10.0

    def test_glb_is_global_min(self, model):
        result = model.compute({"sets": [[-3, 2], [0, 5], [1, 4]]})
        assert result["glb"] == -3.0

    def test_suprema_correct(self, model):
        result = model.compute({"sets": [[1, 2, 3], [10, 20, 30]]})
        assert result["suprema"] == [3.0, 30.0]

    def test_infima_correct(self, model):
        result = model.compute({"sets": [[1, 2, 3], [10, 20, 30]]})
        assert result["infima"] == [1.0, 10.0]

    def test_ala_score_range(self, model):
        result = model.compute({"sets": [[0, 100], [50, 150]]})
        assert 0.0 <= result["ala_score"] < 1.0

    def test_single_set(self, model):
        result = model.compute({"sets": [[7, 3, 9, 1]]})
        assert result["lub"] == 9.0
        assert result["glb"] == 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-387"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "87" in model.islamic_source
