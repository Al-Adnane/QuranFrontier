#!/usr/bin/env python3
"""QuranEthicalParetoFront: Multi-objective optimization for Quranic ethical decisions.

Quran 16:90 commands adl (justice), ihsan (excellence/benevolence), and ita
(giving to kin) while forbidding fahsha and munkar. This module models ethical
decision-making as a multi-objective optimization problem where the three
Quranic objectives — adl, ihsan, and rahmah (mercy) — form a Pareto front.
The compromise solution (the Islamic ethical ideal) is the point nearest to
the ideal utopia point where all objectives are maximized simultaneously.
"""
from typing import Any, Dict, List, Optional, Tuple
import math


class QuranEthicalParetoFront:
    """Multi-objective ethical optimization via Pareto analysis.

    Islamic source: Quran 2:177 (birr = righteousness), 4:135 (justice even
    against self), 16:90 (adl + ihsan + ita). Trade-offs between adl (justice),
    ihsan (excellence), and rahmah (mercy) form the ethical Pareto front. The
    weighted-sum and compromise-distance methods identify the birr solution.
    """

    model_id = "QSM-525"
    islamic_source = (
        "Quran 2:177 (birr = righteousness); 4:135 (justice even against self); "
        "16:90 (adl + ihsan + ita)"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Quran Ethical Pareto Front"
        self.framework = (
            "Multi-objective optimization, Pareto dominance, weighted-sum scalarization, "
            "compromise solution, Quranic ethical objectives"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Pareto dominance: a ≻ b iff ∀i: fi(a) ≥ fi(b) and ∃j: fj(a) > fj(b)",
            "Weighted sum: W(d) = Σ wi*fi(d)  (weighted ethical score)",
            "Utopia point: f* = (max_adl, max_ihsan, max_rahmah)",
            "Compromise solution: argmin ||f(d) - f*||₂",
            "Pareto front: set of non-dominated decisions",
            "Objectives: f1=adl (justice), f2=ihsan (excellence), f3=rahmah (mercy)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Pareto dominance: a ≻ b iff ∀i: fi(a) ≥ fi(b) and ∃j: fj(a) > fj(b)",
            "Weighted sum W = Σwi*fi",
            "Compromise solution = argmin ||f - f*||",
            "Hypervolume indicator: volume dominated by Pareto front",
            "Diversity: spread of Pareto front solutions",
        ]

    def _dominates(
        self, a: Dict[str, float], b: Dict[str, float], objectives: List[str]
    ) -> bool:
        """Return True if decision a Pareto-dominates decision b."""
        all_geq = all(a.get(obj, 0.0) >= b.get(obj, 0.0) for obj in objectives)
        any_gt = any(a.get(obj, 0.0) > b.get(obj, 0.0) for obj in objectives)
        return all_geq and any_gt

    def _pareto_front(
        self, decisions: List[Dict[str, float]], objectives: List[str]
    ) -> List[int]:
        """Return indices of Pareto-optimal (non-dominated) decisions."""
        n = len(decisions)
        dominated = [False] * n
        for i in range(n):
            for j in range(n):
                if i != j and not dominated[i]:
                    if self._dominates(decisions[j], decisions[i], objectives):
                        dominated[i] = True
                        break
        return [i for i in range(n) if not dominated[i]]

    def _weighted_sum(
        self, decision: Dict[str, float], weights: List[float], objectives: List[str]
    ) -> float:
        """Compute weighted ethical score for a decision."""
        total = 0.0
        for w, obj in zip(weights, objectives):
            total += w * decision.get(obj, 0.0)
        return total

    def _euclidean_distance(
        self, decision: Dict[str, float], ideal: Dict[str, float], objectives: List[str]
    ) -> float:
        """Compute distance from decision to ideal utopia point."""
        return math.sqrt(
            sum((decision.get(obj, 0.0) - ideal.get(obj, 0.0)) ** 2
                for obj in objectives)
        )

    def _normalize_weights(self, weights: List[float]) -> List[float]:
        """Normalize weights to sum to 1."""
        total = sum(weights)
        if total <= 0:
            n = len(weights)
            return [1.0 / n] * n if n > 0 else weights
        return [w / total for w in weights]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Pareto front and ethical compromise solution.

        Parameters
        ----------
        inputs:
            decisions : List[Dict] — each dict has keys 'adl', 'ihsan', 'rahmah'
            weights   : List[float] — importance weights for [adl, ihsan, rahmah]

        Returns
        -------
        dict with keys:
            objectives, n_decisions, pareto_front_indices, pareto_front_decisions,
            pareto_front_size, weighted_scores, best_weighted_index,
            best_weighted_decision, utopia_point, compromise_distances,
            best_compromise_index, best_compromise_decision,
            weights_used, ethical_balance_score
        """
        objectives: List[str] = ["adl", "ihsan", "rahmah"]
        decisions: List[Dict[str, float]] = [
            {k: float(v) for k, v in d.items()}
            for d in inputs.get("decisions", [
                {"adl": 0.8, "ihsan": 0.6, "rahmah": 0.4},
                {"adl": 0.5, "ihsan": 0.9, "rahmah": 0.7},
                {"adl": 0.9, "ihsan": 0.3, "rahmah": 0.2},
            ])
        ]
        raw_weights: List[float] = [float(w) for w in inputs.get("weights", [0.4, 0.3, 0.3])]

        if not decisions:
            decisions = [{"adl": 1.0, "ihsan": 1.0, "rahmah": 1.0}]

        # Normalize weights
        weights = self._normalize_weights(raw_weights)

        n = len(decisions)

        # Pareto front
        pareto_indices = self._pareto_front(decisions, objectives)
        pareto_decisions = [decisions[i] for i in pareto_indices]

        # Weighted scores for all decisions
        weighted_scores = [
            self._weighted_sum(d, weights, objectives) for d in decisions
        ]
        best_weighted_index = max(range(n), key=lambda i: weighted_scores[i])

        # Utopia point (ideal: max of each objective independently)
        utopia: Dict[str, float] = {
            obj: max(d.get(obj, 0.0) for d in decisions) for obj in objectives
        }

        # Compromise distances from utopia
        distances = [self._euclidean_distance(d, utopia, objectives) for d in decisions]
        best_compromise_index = min(range(n), key=lambda i: distances[i])

        # Ethical balance score: average of objectives for best weighted decision
        bd = decisions[best_weighted_index]
        ethical_balance_score = sum(bd.get(obj, 0.0) for obj in objectives) / len(objectives)

        return {
            "objectives": objectives,
            "n_decisions": n,
            "pareto_front_indices": pareto_indices,
            "pareto_front_decisions": pareto_decisions,
            "pareto_front_size": len(pareto_indices),
            "weighted_scores": weighted_scores,
            "best_weighted_index": best_weighted_index,
            "best_weighted_decision": decisions[best_weighted_index],
            "utopia_point": utopia,
            "compromise_distances": distances,
            "best_compromise_index": best_compromise_index,
            "best_compromise_decision": decisions[best_compromise_index],
            "weights_used": weights,
            "ethical_balance_score": ethical_balance_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks for Quranic ethical Pareto front."""
        checks = []

        decisions = [
            {"adl": 0.8, "ihsan": 0.6, "rahmah": 0.4},
            {"adl": 0.5, "ihsan": 0.9, "rahmah": 0.7},
            {"adl": 0.9, "ihsan": 0.3, "rahmah": 0.2},
        ]
        result = self.compute({
            "decisions": decisions,
            "weights": [0.4, 0.3, 0.3],
        })

        # Check 1: Pareto front is non-empty
        checks.append({
            "name": "pareto_front_non_empty",
            "passed": result["pareto_front_size"] > 0,
            "detail": f"Pareto front has {result['pareto_front_size']} solution(s)",
        })

        # Check 2: weights sum to 1
        w_sum = sum(result["weights_used"])
        checks.append({
            "name": "weights_normalized",
            "passed": abs(w_sum - 1.0) < 1e-9,
            "detail": f"Weights sum = {w_sum:.6f}",
        })

        # Check 3: best weighted score is maximum
        max_score = max(result["weighted_scores"])
        best_score = result["weighted_scores"][result["best_weighted_index"]]
        checks.append({
            "name": "best_weighted_is_max",
            "passed": abs(best_score - max_score) < 1e-9,
            "detail": f"Best score = {best_score:.4f} = max {max_score:.4f}",
        })

        # Check 4: compromise solution has minimum distance to utopia
        min_dist = min(result["compromise_distances"])
        best_dist = result["compromise_distances"][result["best_compromise_index"]]
        checks.append({
            "name": "compromise_is_nearest_utopia",
            "passed": abs(best_dist - min_dist) < 1e-9,
            "detail": f"Compromise distance = {best_dist:.4f} = min {min_dist:.4f}",
        })

        # Check 5: dominance test — pure domination scenario
        a = {"adl": 0.9, "ihsan": 0.9, "rahmah": 0.9}
        b = {"adl": 0.5, "ihsan": 0.5, "rahmah": 0.5}
        model_temp = QuranEthicalParetoFront()
        checks.append({
            "name": "dominance_correct",
            "passed": model_temp._dominates(a, b, ["adl", "ihsan", "rahmah"]),
            "detail": "a(0.9,0.9,0.9) correctly dominates b(0.5,0.5,0.5)",
        })

        # Check 6: Islamic source present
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
