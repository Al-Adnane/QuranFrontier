#!/usr/bin/env python3
"""AlAnbiyaEnsembleProphets: Ensemble learning from multiple prophetic sources.

Quran 21:7 states: "We did not send before you except men We revealed to —
so ask the people of the reminder if you do not know." This captures the
wisdom of consulting many knowledgeable sources. Modelled as weighted ensemble
averaging: the combined prediction of multiple weak learners surpasses any
individual, and diversity among learners further reduces error.
"""
from typing import Any, Dict, List, Optional
import math


class AlAnbiyaEnsembleProphets:
    """Weighted ensemble aggregation model.

    Islamic source: Quran 21:7 — 'We did not send before you except men We revealed to'.
    """

    model_id = "QSM-321"
    islamic_source = "Quran 21:7 — 'We did not send except men We revealed to — ask people of reminder'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Anbiya Ensemble Prophets"
        self.framework = "Ensemble learning — wisdom aggregation from multiple sources"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Weighted ensemble: ŷ = Σ(w_i * p_i) / Σw_i",
            "Individual error: e_i = |p_i - y_true|",
            "Ensemble error: e_ens = |ŷ - y_true|",
            "Diversity: D = (1/N) Σ(p_i - ŷ)²  (variance of predictions)",
            "Ambiguity decomposition: E_ens = mean(E_i) - D",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "ŷ = Σ w_i*h_i(x) / Σw_i",
            "e_ens ≤ mean(e_i)  (ensemble benefit)",
            "D = Σ w_i*(p_i - ŷ)² / Σw_i",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute weighted ensemble prediction and diversity.

        Parameters
        ----------
        inputs:
            prophet_predictions: list of floats — individual predictions.
            weights            : list of floats — importance weights (default uniform).
            true_value         : float — ground truth (default 0.0).

        Returns
        -------
        dict: ensemble_prediction, individual_errors, ensemble_error, diversity, anbiya_score.
        """
        predictions = list(inputs.get("prophet_predictions", [0.6, 0.8, 0.7, 0.5, 0.9]))
        weights = list(inputs.get("weights", []))
        true_value = float(inputs.get("true_value", 0.0))

        if not predictions:
            predictions = [0.5]

        n = len(predictions)
        if not weights or len(weights) != n:
            weights = [1.0] * n

        weights = [max(0.0, w) for w in weights]
        total_w = sum(weights)
        if total_w == 0:
            weights = [1.0] * n
            total_w = float(n)

        # Weighted ensemble prediction
        ensemble_pred = sum(w * p for w, p in zip(weights, predictions)) / total_w

        # Individual errors (MAE)
        individual_errors = [abs(p - true_value) for p in predictions]

        # Ensemble error
        ensemble_error = abs(ensemble_pred - true_value)

        # Diversity (weighted variance of predictions)
        diversity = sum(w * (p - ensemble_pred) ** 2 for w, p in zip(weights, predictions)) / total_w

        # Anbiya score: how much the ensemble improves over the average individual
        mean_ind_err = sum(individual_errors) / n
        improvement = max(0.0, mean_ind_err - ensemble_error)
        anbiya_score = math.tanh(improvement + diversity)

        return {
            "ensemble_prediction": ensemble_pred,
            "individual_errors": individual_errors,
            "ensemble_error": ensemble_error,
            "diversity": diversity,
            "anbiya_score": anbiya_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({
            "prophet_predictions": [0.6, 0.8, 0.7],
            "weights": [1.0, 1.0, 1.0],
            "true_value": 0.7,
        })

        checks.append({
            "name": "ensemble_pred_in_range",
            "passed": min([0.6, 0.8, 0.7]) <= r["ensemble_prediction"] <= max([0.6, 0.8, 0.7]),
            "detail": "Ensemble prediction is within individual prediction range",
        })
        checks.append({
            "name": "diversity_non_negative",
            "passed": r["diversity"] >= 0.0,
            "detail": "Diversity is non-negative",
        })
        checks.append({
            "name": "individual_errors_list",
            "passed": isinstance(r["individual_errors"], list) and len(r["individual_errors"]) == 3,
            "detail": "Individual errors list has correct length",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
