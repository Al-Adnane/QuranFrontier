"""
Tests for the Uncertainty Layer (Tasks 14-18).

Covers:
  Task 14 - ConfidenceCalculator
  Task 15 - CalibrationEngine
  Task 16 - UncertaintyPropagator
  Task 17 - EvidenceTracker
  Task 18 - UncertaintyExporter
"""

import math
import os
import sys
import tempfile

import pytest

# Make sure the repo root is on the path regardless of how pytest is invoked
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from nomos.uncertainty import (
    CalibrationEngine,
    ConfidenceCalculator,
    EvidenceTracker,
    UncertaintyExporter,
    UncertaintyPropagator,
)


# ======================================================================
# Task 14 - ConfidenceCalculator
# ======================================================================

class TestConfidenceCalculator:
    """Tests for ConfidenceCalculator."""

    def setup_method(self):
        self.calc = ConfidenceCalculator()

    def test_calculate_returns_value_in_range(self):
        claim = {
            "factual_accuracy": 0.9,
            "source_attribution": 0.8,
            "uncertainty_calibration": 0.7,
            "consistency": 0.6,
        }
        score = self.calc.calculate(claim)
        assert 0.0 <= score <= 1.0

    def test_calculate_uses_correct_weights(self):
        # All components = 1.0 -> weighted sum must be 1.0
        claim = {
            "factual_accuracy": 1.0,
            "source_attribution": 1.0,
            "uncertainty_calibration": 1.0,
            "consistency": 1.0,
        }
        assert self.calc.calculate(claim) == pytest.approx(1.0, abs=1e-5)

    def test_calculate_defaults_missing_components_to_half(self):
        # Empty claim: all components default to 0.5 -> score = 0.5
        score = self.calc.calculate({})
        assert score == pytest.approx(0.5, abs=1e-5)

    def test_calculate_clamps_out_of_range_component(self):
        claim = {"factual_accuracy": 2.0, "source_attribution": -1.0}
        score = self.calc.calculate(claim)
        assert 0.0 <= score <= 1.0

    def test_bayesian_update_neutral_evidence_unchanged(self):
        # evidence_strength = 0.5 is neutral -> posterior == prior
        prior = 0.6
        posterior = self.calc.update_bayesian(prior, 0.5)
        assert posterior == pytest.approx(prior, abs=1e-4)

    def test_bayesian_update_strong_evidence_increases_confidence(self):
        prior = 0.5
        posterior = self.calc.update_bayesian(prior, 0.9)
        assert posterior > prior

    def test_bayesian_update_weak_evidence_decreases_confidence(self):
        prior = 0.5
        posterior = self.calc.update_bayesian(prior, 0.1)
        assert posterior < prior

    def test_bayesian_update_returns_valid_probability(self):
        result = self.calc.update_bayesian(0.3, 0.8)
        assert 0.0 <= result <= 1.0

    def test_classify_confidence_high(self):
        assert self.calc.classify_confidence(0.9) == "high"

    def test_classify_confidence_medium(self):
        assert self.calc.classify_confidence(0.6) == "medium"

    def test_classify_confidence_low(self):
        assert self.calc.classify_confidence(0.3) == "low"

    def test_classify_confidence_unverified(self):
        assert self.calc.classify_confidence(0.0) == "unverified"

    def test_batch_calculate_length(self):
        claims = [{"factual_accuracy": 0.8}, {"factual_accuracy": 0.3}]
        results = self.calc.batch_calculate(claims)
        assert len(results) == 2

    def test_batch_calculate_adds_score_and_tier(self):
        claims = [{"factual_accuracy": 0.9}]
        result = self.calc.batch_calculate(claims)[0]
        assert "confidence_score" in result
        assert "confidence_tier" in result

    def test_batch_calculate_preserves_original_fields(self):
        claims = [{"factual_accuracy": 0.7, "my_field": "hello"}]
        result = self.calc.batch_calculate(claims)[0]
        assert result["my_field"] == "hello"


# ======================================================================
# Task 15 - CalibrationEngine
# ======================================================================

class TestCalibrationEngine:
    """Tests for CalibrationEngine."""

    def setup_method(self):
        self.engine = CalibrationEngine()

    def test_brier_score_perfect(self):
        # Perfect predictions -> Brier score = 0
        preds = [1.0, 0.0, 1.0]
        outs  = [1,   0,   1  ]
        assert self.engine.brier_score(preds, outs) == pytest.approx(0.0, abs=1e-6)

    def test_brier_score_worst(self):
        # Completely wrong -> Brier score = 1
        preds = [0.0, 1.0]
        outs  = [1,   0  ]
        assert self.engine.brier_score(preds, outs) == pytest.approx(1.0, abs=1e-6)

    def test_brier_score_random_guess(self):
        # All predictions 0.5 -> Brier score = 0.25
        preds = [0.5] * 100
        outs  = [1, 0] * 50
        assert self.engine.brier_score(preds, outs) == pytest.approx(0.25, abs=1e-6)

    def test_brier_score_raises_on_length_mismatch(self):
        with pytest.raises(ValueError):
            self.engine.brier_score([0.5, 0.6], [1])

    def test_calibrate_returns_dict_with_brier(self):
        preds = [0.7, 0.3, 0.8]
        outs  = [1,   0,   1  ]
        result = self.engine.calibrate(preds, outs)
        assert isinstance(result, dict)
        assert "brier_score" in result

    def test_reliability_curve_bin_count(self):
        preds = [i / 10 for i in range(10)]
        outs  = [1 if p > 0.5 else 0 for p in preds]
        curve = self.engine.reliability_curve(preds, outs)
        n_bins = self.engine.n_bins
        assert len(curve["mean_predicted"]) == n_bins
        assert len(curve["mean_actual"]) == n_bins

    def test_generate_report_after_calibrate(self):
        preds = [0.6, 0.4]
        outs  = [1,   0  ]
        self.engine.calibrate(preds, outs)
        report = self.engine.generate_report()
        assert report["n_calibration_runs"] == 1

    def test_generate_report_empty(self):
        report = self.engine.generate_report()
        assert report["n_calibration_runs"] == 0


# ======================================================================
# Task 16 - UncertaintyPropagator
# ======================================================================

class TestUncertaintyPropagator:
    """Tests for UncertaintyPropagator."""

    def setup_method(self):
        self.prop = UncertaintyPropagator()

    def test_combine_uncertainties_empty(self):
        assert self.prop.combine_uncertainties([]) == 0.0

    def test_combine_uncertainties_single(self):
        assert self.prop.combine_uncertainties([0.4]) == pytest.approx(0.4, abs=1e-5)

    def test_combine_uncertainties_two_values(self):
        # 1 - (1-0.3)(1-0.4) = 1 - 0.7*0.6 = 1 - 0.42 = 0.58
        result = self.prop.combine_uncertainties([0.3, 0.4])
        assert result == pytest.approx(0.58, abs=1e-5)

    def test_combine_uncertainties_result_in_range(self):
        result = self.prop.combine_uncertainties([0.2, 0.5, 0.7])
        assert 0.0 <= result <= 1.0

    def test_propagate_no_related(self):
        claim = {"confidence_score": 0.6}
        result = self.prop.propagate(claim, [])
        assert result == pytest.approx(0.4, abs=1e-5)

    def test_propagate_with_related(self):
        claim = {"confidence_score": 0.8}
        related = [{"confidence_score": 0.4}]
        result = self.prop.propagate(claim, related)
        assert 0.0 <= result <= 1.0

    def test_flag_high_uncertainty_filters_correctly(self):
        claims = [
            {"confidence_score": 0.1, "id": "a"},  # uncertainty=0.9
            {"confidence_score": 0.9, "id": "b"},  # uncertainty=0.1
        ]
        flagged = self.prop.flag_high_uncertainty(claims, threshold=0.5)
        assert len(flagged) == 1
        assert flagged[0]["id"] == "a"

    def test_flag_high_uncertainty_adds_uncertainty_key(self):
        claims = [{"confidence_score": 0.2}]
        flagged = self.prop.flag_high_uncertainty(claims, threshold=0.5)
        assert "uncertainty" in flagged[0]


# ======================================================================
# Task 17 - EvidenceTracker
# ======================================================================

class TestEvidenceTracker:
    """Tests for EvidenceTracker."""

    def setup_method(self):
        self.tracker = EvidenceTracker()

    def test_score_evidence_quran_is_highest(self):
        ev = {"source_type": "quran"}
        assert self.tracker.score_evidence(ev) == pytest.approx(1.0, abs=0.1)

    def test_score_evidence_unknown_is_low(self):
        ev = {"source_type": "unknown"}
        assert self.tracker.score_evidence(ev) < 0.5

    def test_score_evidence_in_range(self):
        for src in ["quran", "hadith_sahih", "hadith_daif", "secondary", "unknown"]:
            score = self.tracker.score_evidence({"source_type": src})
            assert 0.0 <= score <= 1.0

    def test_score_evidence_with_text_bonus(self):
        ev_no_text  = {"source_type": "classical_scholar"}
        ev_with_text = {"source_type": "classical_scholar", "text": "Ibn Taymiyya said..."}
        assert self.tracker.score_evidence(ev_with_text) >= self.tracker.score_evidence(ev_no_text)

    def test_track_evidence_stores_entry(self):
        self.tracker.track_evidence("claim_001", {"source_type": "quran", "text": "verse"})
        summary = self.tracker.get_evidence_summary("claim_001")
        assert summary["n_evidence"] == 1

    def test_get_evidence_summary_unknown_claim(self):
        summary = self.tracker.get_evidence_summary("nonexistent_claim")
        assert summary["n_evidence"] == 0
        assert summary["mean_score"] == 0.0

    def test_link_to_source_appears_in_summary(self):
        self.tracker.track_evidence("claim_002", {"source_type": "hadith_sahih"})
        summary = self.tracker.get_evidence_summary("claim_002")
        ev_id = summary["evidence"][0]["evidence_id"]
        self.tracker.link_to_source(ev_id, {"title": "Sahih al-Bukhari"})
        summary2 = self.tracker.get_evidence_summary("claim_002")
        assert "source" in summary2["evidence"][0]
        assert summary2["evidence"][0]["source"]["title"] == "Sahih al-Bukhari"


# ======================================================================
# Task 18 - UncertaintyExporter
# ======================================================================

class TestUncertaintyExporter:
    """Tests for UncertaintyExporter."""

    def setup_method(self):
        self.exporter = UncertaintyExporter()

    def test_generate_report_returns_dict(self):
        data = [{"confidence_score": 0.8, "confidence_tier": "high"}]
        report = self.exporter.generate_report(data)
        assert isinstance(report, dict)

    def test_generate_report_empty_input(self):
        report = self.exporter.generate_report([])
        assert report["n_claims"] == 0

    def test_generate_report_correct_n_claims(self):
        data = [{"confidence_score": s} for s in [0.9, 0.6, 0.3]]
        report = self.exporter.generate_report(data)
        assert report["n_claims"] == 3

    def test_generate_report_mean_in_range(self):
        data = [{"confidence_score": s} for s in [0.2, 0.8]]
        report = self.exporter.generate_report(data)
        assert report["mean_confidence"] == pytest.approx(0.5, abs=1e-5)

    def test_generate_report_has_tier_counts(self):
        data = [
            {"confidence_score": 0.9},
            {"confidence_score": 0.6},
            {"confidence_score": 0.3},
        ]
        report = self.exporter.generate_report(data)
        assert "tier_counts" in report
        assert sum(report["tier_counts"].values()) == 3

    def test_visualize_distribution_bin_count(self):
        scores = [i / 20 for i in range(21)]
        viz = self.exporter.visualize_distribution(scores, n_bins=10)
        assert len(viz["counts"]) == 10
        assert len(viz["bin_edges"]) == 11

    def test_visualize_distribution_total_count(self):
        scores = [0.1, 0.5, 0.9]
        viz = self.exporter.visualize_distribution(scores)
        assert sum(viz["counts"]) == 3

    def test_export_json_creates_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            filepath = os.path.join(tmp, "sub", "test_export.json")
            self.exporter.export_json({"key": "value"}, filepath)
            assert os.path.exists(filepath)

    def test_export_json_content_is_valid(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            filepath = os.path.join(tmp, "out.json")
            self.exporter.export_json({"score": 0.75}, filepath)
            with open(filepath) as fh:
                data = json.load(fh)
            assert data["score"] == pytest.approx(0.75)
