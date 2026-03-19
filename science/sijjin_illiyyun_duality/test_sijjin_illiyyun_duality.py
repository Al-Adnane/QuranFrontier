#!/usr/bin/env python3
"""Tests for SijjinIlliyyunDuality (QSM-508)."""
import pytest
from science.sijjin_illiyyun_duality.sijjin_illiyyun_duality import SijjinIlliyyunDuality


class TestSijjinIlliyyunDuality:

    @pytest.fixture
    def model(self):
        return SijjinIlliyyunDuality()

    # Initialisation
    def test_initialization(self, model):
        assert model.model_id == "QSM-508"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("illiyyun_entropy", "sijjin_entropy", "total_entropy",
                    "righteous_fraction", "duality_score"):
            assert key in result

    def test_illiyyun_entropy_nonneg(self, model):
        result = model.compute({})
        assert result["illiyyun_entropy"] >= 0

    def test_sijjin_entropy_nonneg(self, model):
        result = model.compute({})
        assert result["sijjin_entropy"] >= 0

    def test_righteous_fraction_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["righteous_fraction"] <= 1.0

    def test_duality_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["duality_score"] < 1.0

    def test_all_righteous(self, model):
        result = model.compute({"moral_scores": [0.6, 0.7, 0.8, 0.9, 1.0]})
        assert result["righteous_fraction"] == pytest.approx(1.0)
        assert result["sijjin_entropy"] == pytest.approx(0.0, abs=1e-9)

    def test_all_wicked(self, model):
        result = model.compute({"moral_scores": [0.1, 0.2, 0.3, 0.4, 0.5]})
        assert result["righteous_fraction"] == pytest.approx(0.0)
        assert result["illiyyun_entropy"] == pytest.approx(0.0, abs=1e-9)

    def test_total_entropy_sum(self, model):
        result = model.compute({"moral_scores": [0.3, 0.5, 0.7, 0.8]})
        assert result["total_entropy"] == pytest.approx(
            result["illiyyun_entropy"] + result["sijjin_entropy"], rel=1e-9
        )

    def test_mixed_scores(self, model):
        result = model.compute({"moral_scores": [0.2, 0.4, 0.6, 0.8]})
        assert result["righteous_fraction"] == pytest.approx(0.5)

    # verify()
    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
