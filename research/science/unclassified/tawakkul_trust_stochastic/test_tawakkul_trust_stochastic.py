#!/usr/bin/env python3
"""
Tests for TawakkulTrustStochastic (QSM-051)
"""
import pytest
from research.science.unclassified.tawakkul_trust_stochastic.tawakkul_trust_stochastic import TawakkulTrustStochastic


class TestTawakkulTrustStochastic:

    @pytest.fixture
    def model(self):
        return TawakkulTrustStochastic()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-051"
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"
        assert "Bayesian" in model.framework

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert any("Bayesian" in s for s in structures)
        assert any("secretary" in s.lower() or "stopping" in s.lower() for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert any("Bayes" in eq for eq in equations)
        assert any("secretary" in eq.lower() or "k*" in eq or "floor" in eq.lower() for eq in equations)

    def test_compute_default(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "posterior_trust" in result
        assert "optimal_stopping_time" in result
        assert "expected_outcome" in result

    def test_compute_with_inputs(self, model):
        result = model.compute({
            "prior_confidence": 0.6,
            "evidence_updates": [0.7, 0.8, 0.9],
            "n_decisions": 20,
        })
        assert isinstance(result, dict)
        assert 0.0 <= result["posterior_trust"] <= 1.0
        assert result["optimal_stopping_time"] >= 1
        assert result["optimal_stopping_time"] <= 20

    def test_positive_evidence_raises_trust(self, model):
        """Positive evidence (> 0.5) should increase posterior trust above prior."""
        result = model.compute({
            "prior_confidence": 0.5,
            "evidence_updates": [0.8, 0.9, 0.85],
        })
        assert result["posterior_trust"] > 0.5

    def test_negative_evidence_lowers_trust(self, model):
        """Negative evidence (< 0.5) should decrease posterior trust below prior."""
        result = model.compute({
            "prior_confidence": 0.5,
            "evidence_updates": [0.1, 0.2, 0.15],
        })
        assert result["posterior_trust"] < 0.5

    def test_tawakkul_score_bounds(self, model):
        for prior in [0.1, 0.5, 0.9]:
            result = model.compute({"prior_confidence": prior, "evidence_updates": [0.6, 0.7]})
            assert 0.0 <= result["tawakkul_score"] <= 1.0, f"Score out of bounds for prior={prior}"

    def test_optimal_stopping_bounds(self, model):
        result = model.compute({
            "prior_confidence": 0.7,
            "evidence_updates": [],
            "n_decisions": 30,
        })
        k = result["optimal_stopping_time"]
        assert 1 <= k <= 30

    def test_bayesian_detail_present(self, model):
        result = model.compute({"prior_confidence": 0.6, "evidence_updates": [0.7]})
        detail = result.get("bayesian_detail", {})
        assert "alpha" in detail
        assert "beta" in detail
        assert detail["alpha"] > 0
        assert detail["beta"] > 0

    def test_empty_evidence_uses_prior(self, model):
        result = model.compute({"prior_confidence": 0.8, "evidence_updates": []})
        # With no evidence, posterior should remain close to prior
        assert abs(result["posterior_trust"] - 0.8) < 0.2

    def test_verse_reference_present(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "3:159" in result["verse_reference"] or "65:3" in result["verse_reference"]

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0
        assert all(c["passed"] for c in result["checks"])

    def test_non_dict_input_handled(self, model):
        """Model should handle non-dict input gracefully."""
        result = model.compute(None)
        assert isinstance(result, dict)

    def test_n_evidence_points_tracked(self, model):
        evidence = [0.6, 0.7, 0.8, 0.9]
        result = model.compute({"evidence_updates": evidence})
        assert result["bayesian_detail"]["n_evidence_points"] == len(evidence)
