#!/usr/bin/env python3
"""AlHakamJudgmentFunction: Al-Hakam as Bayes-optimal decision function.

Al-Hakam (الحكم, The Judge) is modelled as the Bayes-optimal classifier that
minimises expected loss. The judgment h*(x) = argmax_y P(y|x) selects the
most probable outcome given evidence, minimising Bayes risk R(h) = E[L(y,h(x))].
Divine judgment is perfect — zero irreducible error beyond the Bayes limit.
"""
from typing import Any, Dict, List, Optional
import math


class AlHakamJudgmentFunction:
    """Bayes-optimal decision model grounded in Al-Hakam (The Judge).

    Islamic source: Quran Al-An'am:114 and Al-Hajj:69 — Allah judges between
    His servants in that wherein they differ. Al-Hakam is formalised as
    h*(x) = argmax_y P(y|x), the Bayes-optimal rule minimising expected loss.
    """

    model_id = "QSM-594"
    islamic_source = "Quran Al-An'am:114; Al-Hajj:69 (Al-Hakam — the supreme Judge)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Hakam Judgment Function"
        self.framework = "Bayes optimal classifier, expected risk minimisation, decision theory"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Bayes optimal rule: h*(x) = argmax_y P(y|x)",
            "Risk: R(h) = E[L(y, h(x))] = sum_{x,y} L(y,h(x)) P(x,y)",
            "Bayes risk: R* = R(h*) = minimum achievable risk",
            "0-1 loss: L(y, y_hat) = 0 if y==y_hat else 1",
            "Posterior: P(y|x) = P(x|y)*P(y) / P(x) (Bayes theorem)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "h*(x) = argmax_y P(y|x)",
            "R(h) = sum_x P(x) * L(y_true, h(x))",
            "Bayes_risk = 1 - sum_x max_y P(y|x) * P(x)",
            "accuracy = 1 - empirical_risk",
            "P(y|x) = P(x|y) * P(y) / P(x)  (Bayes update)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Bayes-optimal judgment to a set of class posteriors.

        Parameters
        ----------
        inputs:
            posteriors : List[float] — P(y=k|x) for k=0,1,...,K-1 (need not sum to 1;
                         will be normalised). Default: [0.2, 0.7, 0.1].
            true_label : int — ground truth class index (default 1).

        Returns
        -------
        dict with keys:
            predicted_class  : argmax of normalised posteriors.
            max_posterior    : max P(y|x).
            bayes_risk_bound : 1 - max_posterior (minimum achievable error for this x).
            is_correct       : predicted_class == true_label.
            posteriors_norm  : normalised posterior probabilities.
        """
        raw = inputs.get("posteriors", [0.2, 0.7, 0.1])
        posteriors: list = [float(p) for p in raw]
        true_label = int(inputs.get("true_label", 1))

        total = sum(posteriors)
        if total <= 0:
            total = 1.0
        posteriors_norm = [p / total for p in posteriors]

        predicted_class = posteriors_norm.index(max(posteriors_norm))
        max_posterior = max(posteriors_norm)
        bayes_risk_bound = 1.0 - max_posterior
        is_correct = (predicted_class == true_label)

        return {
            "predicted_class": predicted_class,
            "max_posterior": max_posterior,
            "bayes_risk_bound": bayes_risk_bound,
            "is_correct": is_correct,
            "posteriors_norm": posteriors_norm,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"posteriors": [0.1, 0.8, 0.1], "true_label": 1})
        checks.append({
            "name": "correct_prediction",
            "passed": r["is_correct"] is True,
            "detail": "Bayes classifier selects highest posterior class",
        })

        checks.append({
            "name": "posteriors_sum_to_one",
            "passed": abs(sum(r["posteriors_norm"]) - 1.0) < 1e-10,
            "detail": "Normalised posteriors sum to 1",
        })

        checks.append({
            "name": "bayes_risk_in_range",
            "passed": 0.0 <= r["bayes_risk_bound"] <= 1.0,
            "detail": "Bayes risk bound is a valid probability",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
