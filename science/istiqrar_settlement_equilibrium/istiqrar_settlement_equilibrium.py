#!/usr/bin/env python3
"""IstiqrarSettlementEquilibrium: Embryonic implantation as ecological niche settlement.

Istiqrar (settlement/implantation) from Quran 23:13 is modelled via an
ecological Lotka-Volterra-style equation: the embryo (N) grows logistically
in the uterine niche but faces predation from the maternal immune response (P).
Equilibrium represents successful implantation.
"""
from typing import Any, Dict, List, Optional
import math


class IstiqrarSettlementEquilibrium:
    """Ecological niche model of istiqrar (embryonic settlement).

    Islamic source: Quran 23:13 (Al-Mu'minun:13).
    """

    model_id = "QSM-539"
    islamic_source = "Quran 23:13 (Al-Mu'minun:13) — 'thumma ja'alnahu nutfah fi qararin makin'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Istiqrar Settlement Equilibrium"
        self.framework = (
            "Embryonic implantation as ecological niche settlement with maternal "
            "immune response; Lotka-Volterra dynamics"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Logistic growth: dN/dt = r*N*(1 - N/K)",
            "Predation: dN/dt = r*N*(1 - N/K) - alpha*N*P",
            "Immune dynamics: dP/dt = beta*N*P - delta*P",
            "Equilibrium: N* = K*(1 - alpha*P*/r); P* = r*(1-N*/K)/alpha",
            "Stability condition: r > alpha*P for implantation success",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dN/dt = r*N*(1 - N/K) - alpha*N*P",
            "Equilibrium N*: solve r*(1 - N*/K) = alpha*P*",
            "Settlement condition: N(t) -> N* > 0 (stable coexistence)",
            "Carrying capacity K represents uterine niche capacity",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate one Euler step of embryo-immune dynamics.

        Parameters
        ----------
        inputs:
            N0    : float — initial embryo population (default 0.01).
            P0    : float — initial immune response (default 0.5).
            r     : float — embryo growth rate (default 2.0).
            K     : float — carrying capacity of uterine niche (default 1.0).
            alpha : float — immune predation coefficient (default 0.5).
            beta  : float — immune activation rate (default 0.3).
            delta : float — immune decay rate (default 0.8).
            dt    : float — time step (default 0.1).

        Returns
        -------
        dict with keys:
            N_next         : embryo population after one step.
            P_next         : immune response after one step.
            dNdt           : rate of embryo change.
            dPdt           : rate of immune change.
            implantation_ok: bool — N growing (dNdt > 0).
        """
        N = float(inputs.get("N0", 0.01))
        P = float(inputs.get("P0", 0.5))
        r = float(inputs.get("r", 2.0))
        K = float(inputs.get("K", 1.0))
        alpha = float(inputs.get("alpha", 0.5))
        beta = float(inputs.get("beta", 0.3))
        delta = float(inputs.get("delta", 0.8))
        dt = float(inputs.get("dt", 0.1))

        if K <= 0:
            K = 1.0

        dNdt = r * N * (1.0 - N / K) - alpha * N * P
        dPdt = beta * N * P - delta * P

        N_next = max(0.0, N + dt * dNdt)
        P_next = max(0.0, P + dt * dPdt)

        return {
            "N_next": N_next,
            "P_next": P_next,
            "dNdt": dNdt,
            "dPdt": dPdt,
            "implantation_ok": dNdt > 0,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Low immune response => embryo grows
        r_grow = self.compute({"N0": 0.01, "P0": 0.01, "r": 2.0, "alpha": 0.5, "K": 1.0})
        # High immune response => embryo shrinks
        r_reject = self.compute({"N0": 0.01, "P0": 10.0, "r": 0.5, "alpha": 2.0, "K": 1.0})

        checks.append({
            "name": "low_immune_embryo_grows",
            "passed": r_grow["implantation_ok"] is True,
            "detail": "Low immune pressure allows embryo growth",
        })
        checks.append({
            "name": "high_immune_rejects",
            "passed": r_reject["implantation_ok"] is False,
            "detail": "High immune pressure prevents implantation",
        })
        checks.append({
            "name": "N_next_nonneg",
            "passed": r_grow["N_next"] >= 0,
            "detail": "Population cannot be negative",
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
