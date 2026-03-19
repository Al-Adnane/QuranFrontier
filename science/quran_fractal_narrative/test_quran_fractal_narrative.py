#!/usr/bin/env python3
"""Tests for QuranFractalNarrative (QSM-531)."""
import math
import pytest
from science.quran_fractal_narrative.quran_fractal_narrative import QuranFractalNarrative


class TestQuranFractalNarrative:

    @pytest.fixture
    def model(self):
        return QuranFractalNarrative()

    @pytest.fixture
    def default_result(self, model):
        return model.compute({
            "template_occurrences": {
                "warning_cycle": 25, "creation_judgment": 18,
                "covenant_betrayal": 12, "nature_signs": 30,
                "eschatology": 20, "virtue_story": 15, "divine_names": 99,
            },
            "surah_count": 114,
        })

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-531"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Fractal" in s or "fractal" in s or "Zipf" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_master_templates(self, model):
        assert len(model.MASTER_TEMPLATES) == 7

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_result):
        for key in ("fractal_dimension", "self_similarity", "compression_ratio",
                    "narrative_entropy", "zipf_alpha", "zipf_r2",
                    "dominant_template", "total_instances", "template_proportions"):
            assert key in default_result

    def test_fractal_dimension_positive(self, model, default_result):
        assert default_result["fractal_dimension"] > 0

    def test_self_similarity_range(self, model, default_result):
        assert 0.0 < default_result["self_similarity"] <= 1.0

    def test_compression_ratio_range(self, model, default_result):
        assert 0.0 < default_result["compression_ratio"] <= 1.0

    def test_narrative_entropy_positive(self, model, default_result):
        assert default_result["narrative_entropy"] > 0

    def test_dominant_template(self, model, default_result):
        assert default_result["dominant_template"] == "divine_names"

    def test_total_instances(self, model, default_result):
        assert default_result["total_instances"] == 219  # 25+18+12+30+20+15+99

    def test_proportions_sum_to_one(self, model, default_result):
        total = sum(default_result["template_proportions"].values())
        assert abs(total - 1.0) < 1e-9

    def test_proportions_non_negative(self, model, default_result):
        for p in default_result["template_proportions"].values():
            assert p >= 0.0

    def test_zipf_alpha_nonzero(self, model, default_result):
        # Zipf alpha is the power-law exponent magnitude (non-zero for any real distribution)
        assert default_result["zipf_alpha"] != 0.0

    def test_zipf_r2_is_float(self, model, default_result):
        # R² is a float (may be negative for poorly-fitting distributions)
        assert isinstance(default_result["zipf_r2"], float)

    def test_surah_coverage_present(self, model, default_result):
        assert "surah_coverage" in default_result
        assert 0.0 <= default_result["surah_coverage"] <= 1.0

    def test_single_template(self, model):
        result = model.compute({"template_occurrences": {"only_one": 10}})
        # Single template: all proportions sum to 1
        assert abs(sum(result["template_proportions"].values()) - 1.0) < 1e-9

    def test_default_inputs(self, model):
        result = model.compute({})
        assert isinstance(result["fractal_dimension"], float)

    # verify()
    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-531"
