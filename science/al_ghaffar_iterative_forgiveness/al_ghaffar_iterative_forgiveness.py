#!/usr/bin/env python3
"""AlGhaffarIterativeForgiveness: Al-Ghaffar as iterative LDPC error correction.

Al-Ghaffar (الغفار) — The All-Forgiving — appears in Nuh:10 and Al-Baqarah:235.
The root ghafara means to cover/forgive repeatedly. This model formalises
repeated forgiveness as LDPC (Low-Density Parity-Check) belief-propagation
decoding: error probability p_e^{(l)} converges to fixed point p* = 0 under
repeated forgiveness iterations, analogous to density-evolution in coding theory.
"""
from typing import Any, Dict, List, Optional
import math


class AlGhaffarIterativeForgiveness:
    """Iterative error correction model of Al-Ghaffar (The All-Forgiving).

    Islamic source: Quran Nuh:10; Al-Baqarah:235
    ('innahu kana ghaffaran' — 'verily He is Ever-Forgiving').
    """

    model_id = "QSM-584"
    islamic_source = "Quran Nuh:10; Al-Baqarah:235 ('innahu kana ghaffaran')"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Ghaffar Iterative Forgiveness"
        self.framework = "LDPC belief propagation, iterative decoding, density evolution"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Error evolution: p_e^{(l)} = f(p_e^{(l-1)})",
            "Fixed point: p* = 0 (perfect forgiveness / zero error)",
            "Density evolution: x^{(l)} = p * lambda(1 - rho(1-x^{(l-1)}))",
            "Convergence: |p_e^{(l)} - p*| < epsilon after L iterations",
            "BEC capacity: rate R = 1 - erasure_prob (forgiveness capacity)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "p_e^{(l)} = p * (1 - (1-p_e^{(l-1)})^{d-1})^{d_v-1}",
            "Fixed point: p* = 0",
            "Convergence rate: geometric decay ~ r^l, r < 1",
            "BEC: p_e^{(l+1)} = p * (p_e^{(l)})^{d_c-1}",
            "Forgiveness: p^{(l+1)} = p * p^{(l)} (multiplicative decay)",
        ]

    def _forgiveness_iteration(self, p: float, p_e: float,
                                d_c: int = 3) -> float:
        """One step of BEC density evolution: p_e^{(l+1)} = p*(p_e^{(l)})^{d_c-1}."""
        if p <= 0 or p_e <= 0:
            return 0.0
        new_p = p * (p_e ** (d_c - 1))
        return min(new_p, 1.0)

    def _iterate(self, p0: float, p_init: float, n_iter: int,
                 d_c: int = 3) -> List[float]:
        """Run n_iter forgiveness iterations."""
        trajectory = [p_init]
        p_e = p_init
        for _ in range(n_iter):
            p_e = self._forgiveness_iteration(p0, p_e, d_c)
            trajectory.append(p_e)
        return trajectory

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute iterative forgiveness (error correction) metrics.

        Parameters
        ----------
        inputs:
            channel_error : float — initial channel error probability (default 0.3).
            n_iterations  : int   — number of forgiveness iterations (default 10).
            d_c           : int   — check node degree (default 3).

        Returns
        -------
        dict with keys:
            initial_error    : p_e^{(0)}.
            final_error      : p_e^{(L)}.
            trajectory       : list of p_e values over iterations.
            converged        : True if final_error < 1e-6.
            forgiveness_ratio: initial / max(final, 1e-15).
        """
        p0: float = float(inputs.get("channel_error", 0.3))
        n_iter: int = int(inputs.get("n_iterations", 10))
        d_c: int = int(inputs.get("d_c", 3))

        p0 = max(0.0, min(1.0, p0))
        if n_iter < 1:
            n_iter = 1
        if d_c < 2:
            d_c = 2

        trajectory = self._iterate(p0, p0, n_iter, d_c)
        final_error = trajectory[-1]
        converged = final_error < 1e-6

        forgiveness_ratio = p0 / max(final_error, 1e-15)

        return {
            "initial_error": p0,
            "final_error": final_error,
            "trajectory": trajectory,
            "converged": converged,
            "forgiveness_ratio": forgiveness_ratio,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"channel_error": 0.3, "n_iterations": 20, "d_c": 4})
        checks.append({
            "name": "error_decreases",
            "passed": r["final_error"] < r["initial_error"],
            "detail": "Iterative forgiveness reduces error probability",
        })
        checks.append({
            "name": "forgiveness_ratio_large",
            "passed": r["forgiveness_ratio"] > 1.0,
            "detail": "Error is reduced by forgiveness",
        })
        # Zero error channel: should stay near zero
        r_zero = self.compute({"channel_error": 0.0, "n_iterations": 5})
        checks.append({
            "name": "zero_error_stays_zero",
            "passed": r_zero["final_error"] < 1e-12,
            "detail": "Zero initial error stays zero under forgiveness",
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
