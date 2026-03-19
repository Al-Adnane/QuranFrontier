#!/usr/bin/env python3
"""Tests for QiraatNunjiyiNunajjiyiAnam (QSM-706)."""
import pytest
from science.qiraat_nunjiyi_nunajjiyi_anam.qiraat_nunjiyi_nunajjiyi_anam import (
    QiraatNunjiyiNunajjiyiAnam,
)


class TestQiraatNunjiyiNunajjiyiAnam:

    @pytest.fixture
    def model(self):
        return QiraatNunjiyiNunajjiyiAnam()

    def test_initialization(self, model):
        assert model.model_id == "QSM-706"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الأنعام" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Form" in s or "Intensive" in s or "intensive" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"form": "ii_intensive", "iterations": 1})
        for key in ("intensity_score", "semantic_type", "aspect", "theological_weight"):
            assert key in result

    def test_form_ii_higher_intensity(self, model):
        r_ii = model.compute({"form": "ii_intensive", "iterations": 3})
        r_iv = model.compute({"form": "iv_simple", "iterations": 3})
        assert r_ii["intensity_score"] > r_iv["intensity_score"]

    def test_intensity_ratio_1_5(self, model):
        r_ii = model.compute({"form": "ii_intensive", "iterations": 4})
        r_iv = model.compute({"form": "iv_simple", "iterations": 4})
        assert abs(r_ii["intensity_score"] / r_iv["intensity_score"] - 1.5) < 1e-6

    def test_form_ii_iterative(self, model):
        result = model.compute({"form": "ii_intensive"})
        assert result["aspect"] == "iterative"

    def test_form_iv_punctual(self, model):
        result = model.compute({"form": "iv_simple"})
        assert result["aspect"] == "punctual"

    def test_intensity_positive(self, model):
        result = model.compute({"form": "ii_intensive", "iterations": 1})
        assert result["intensity_score"] > 0.0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["aspect"] == "iterative"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
