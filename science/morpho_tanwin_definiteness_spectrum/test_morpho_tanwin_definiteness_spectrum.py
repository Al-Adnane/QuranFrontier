#!/usr/bin/env python3
"""Tests for MorphoTanwinDefinitenessSpectrum (QSM-777)."""
import pytest
from science.morpho_tanwin_definiteness_spectrum.morpho_tanwin_definiteness_spectrum import (
    MorphoTanwinDefinitenessSpectrum,
)


class TestMorphoTanwinDefinitenessSpectrum:

    @pytest.fixture
    def model(self):
        return MorphoTanwinDefinitenessSpectrum()

    def test_initialization(self, model):
        assert model.model_id == "QSM-777"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"tanwin_type": "tamkin", "article": False})
        for key in ("definiteness_score", "referent_type", "uniqueness", "existential_import"):
            assert key in result

    def test_article_max_definiteness(self, model):
        result = model.compute({"tanwin_type": "tamkin", "article": True})
        assert result["definiteness_score"] == 1.0
        assert result["uniqueness"] is True

    def test_tamkin_score(self, model):
        result = model.compute({"tanwin_type": "tamkin", "article": False})
        assert result["definiteness_score"] == 0.3

    def test_tankir_score(self, model):
        result = model.compute({"tanwin_type": "tankir", "article": False})
        assert result["definiteness_score"] == 0.1

    def test_muqabala_score(self, model):
        result = model.compute({"tanwin_type": "muqabala", "article": False})
        assert result["definiteness_score"] == 0.5

    def test_iwad_score(self, model):
        result = model.compute({"tanwin_type": "iwad", "article": False})
        assert result["definiteness_score"] == 0.4

    def test_no_uniqueness_without_article(self, model):
        result = model.compute({"tanwin_type": "tamkin", "article": False})
        assert result["uniqueness"] is False

    def test_existential_import_tanwin(self, model):
        result = model.compute({"tanwin_type": "tamkin", "article": False})
        assert result["existential_import"] is True

    def test_definiteness_ordering(self, model):
        scores = [
            model.compute({"tanwin_type": tt, "article": False})["definiteness_score"]
            for tt in ("tankir", "tamkin", "iwad", "muqabala")
        ]
        assert scores == sorted(scores)

    def test_verify(self, model):
        assert model.verify()["valid"] is True
