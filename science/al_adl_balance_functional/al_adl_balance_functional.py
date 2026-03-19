#!/usr/bin/env python3
"""AlAdlBalanceFunctional: Al-Adl as functional torque balance.

Al-Adl (العدل, The Just/Fair) is modelled as a mechanical balance condition:
sum of torques = 0. Divine justice requires that reward for good equals
punishment for evil in magnitude — zero net moral torque. This formalises
the Quranic principle of 'adl as perfect equilibrium.
"""
from typing import Any, Dict, List, Optional
import math


class AlAdlBalanceFunctional:
    """Torque balance model grounded in Al-Adl (The Just).

    Islamic source: Quran Al-An'am:115 (kalima Allah tammat sidqan wa adlan)
    and Al-Nahl:90 (inna Allah ya'muru bil adl). Al-Adl is formalised as
    torque balance: sum_i F_i * d_i = 0, and moral balance: |reward_good| = |punishment_evil|.
    """

    model_id = "QSM-595"
    islamic_source = "Quran Al-An'am:115; Al-Nahl:90 (Al-Adl — divine justice and balance)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Adl Balance Functional"
        self.framework = "Torque balance, moment equilibrium, moral symmetry functional"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Torque balance: sum_i tau_i = sum_i F_i * d_i = 0",
            "Adl condition: |reward_good - punishment_evil| = 0",
            "Lever principle: F_1 * d_1 = F_2 * d_2",
            "Net moment: M_net = sum_i F_i * d_i (signed)",
            "Balance deviation: delta = |M_net| / (sum_i |F_i * d_i|)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "M_net = sum_i F_i * d_i  (signed torques)",
            "adl_condition: M_net == 0",
            "balance_ratio = |M_positive| / |M_negative|  (should be 1 for adl)",
            "deviation = |M_net| / max(|M_positive|, |M_negative|, 1e-10)",
            "adl_score = exp(-|M_net|)  (1 = perfect justice)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute torque balance and adl (justice) score.

        Parameters
        ----------
        inputs:
            forces    : List[float] — force magnitudes (signed; default [1.0, -1.0]).
            distances : List[float] — moment arms (default [1.0, 1.0]).

        Returns
        -------
        dict with keys:
            net_torque    : sum_i F_i * d_i.
            adl_score     : exp(-|net_torque|), = 1 for perfect balance.
            is_balanced   : bool, |net_torque| < tolerance.
            torques       : individual torque contributions.
            balance_ratio : |positive_torque| / max(|negative_torque|, 1e-10).
        """
        forces = [float(f) for f in inputs.get("forces", [1.0, -1.0])]
        distances = [float(d) for d in inputs.get("distances", [1.0, 1.0])]
        tol = float(inputs.get("tolerance", 1e-9))

        # Pad shorter list
        n = max(len(forces), len(distances))
        while len(forces) < n:
            forces.append(0.0)
        while len(distances) < n:
            distances.append(1.0)

        torques = [forces[i] * distances[i] for i in range(n)]
        net_torque = sum(torques)
        adl_score = math.exp(-abs(net_torque))
        is_balanced = abs(net_torque) < tol

        pos_torque = sum(t for t in torques if t > 0)
        neg_torque = abs(sum(t for t in torques if t < 0))
        balance_ratio = pos_torque / max(neg_torque, 1e-10)

        return {
            "net_torque": net_torque,
            "adl_score": adl_score,
            "is_balanced": is_balanced,
            "torques": torques,
            "balance_ratio": balance_ratio,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"forces": [5.0, -5.0], "distances": [1.0, 1.0]})
        checks.append({
            "name": "perfect_balance",
            "passed": r["is_balanced"] is True,
            "detail": "Equal and opposite torques yield zero net torque",
        })

        checks.append({
            "name": "adl_score_at_balance",
            "passed": abs(r["adl_score"] - 1.0) < 1e-9,
            "detail": "adl_score = 1 when perfectly balanced",
        })

        r2 = self.compute({"forces": [5.0, -3.0], "distances": [1.0, 1.0]})
        checks.append({
            "name": "imbalance_reduces_score",
            "passed": r2["adl_score"] < 1.0,
            "detail": "adl_score < 1 when imbalanced",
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
