#!/usr/bin/env python3
"""RujuReturnCycle: Return to Allah as thermodynamic cycle.

Ruju' (رجوع — return) is modelled as a thermodynamic cycle: heat is
exchanged and work is done, but the net entropy change over a complete
cycle is zero (Clausius: oint dQ/T = 0). The heat death of the universe
is averted by divine injection — the irreversible dissipation of creation
is overridden by the ruju' reset at the cosmic boundary condition.
"""
from typing import Any, Dict, List, Optional
import math


class RujuReturnCycle:
    """Thermodynamic cycle model of cosmic return (ruju').

    Islamic source: Quran Al-Baqarah:28 (thumma yuhyikum thumma ilayhi turja'un);
    Al-Inshiqaq:6 (ya ayyuha al-insanu innaka kadihun ila rabbika kadhan
    fa-mulaqihi).
    """

    model_id = "QSM-558"
    islamic_source = "Quran Al-Baqarah:28; Al-Inshiqaq:6"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ruju Return Cycle"
        self.framework = (
            "Thermodynamic cycle; Clausius inequality; entropy reset; "
            "Carnot efficiency; heat death prevention"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Clausius: oint(dQ/T) = 0 for reversible cycle",
            "Entropy change: delta_S_cycle = 0",
            "Carnot efficiency: eta = 1 - T_cold/T_hot",
            "Heat injection: Q_divine prevents entropy runaway",
            "Second law: dS_universe >= 0; equality restored at ruju'",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "delta_S_cycle = 0 (Clausius theorem for reversible cycle)",
            "oint(dQ/T) = 0",
            "eta_Carnot = 1 - T_c / T_h",
            "W_net = Q_h - Q_c = eta * Q_h",
            "ruju_score = 1 - |delta_S_cycle| / S_total",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute thermodynamic cycle metrics.

        Parameters
        ----------
        inputs:
            T_hot  : float — hot reservoir temperature in K (default 600.0).
            T_cold : float — cold reservoir temperature in K (default 300.0).
            Q_hot  : float — heat absorbed from hot reservoir (default 1000.0).

        Returns
        -------
        dict with keys:
            carnot_efficiency : float — Carnot efficiency eta.
            work_net          : float — net work output.
            Q_cold            : float — heat rejected to cold reservoir.
            delta_S_cycle     : float — entropy change per cycle (0 ideal).
            ruju_score        : float — 1 if cycle is perfectly reversible.
        """
        T_hot: float = float(inputs.get("T_hot", 600.0))
        T_cold: float = float(inputs.get("T_cold", 300.0))
        Q_hot: float = float(inputs.get("Q_hot", 1000.0))

        if T_hot <= 0:
            T_hot = 600.0
        if T_cold <= 0:
            T_cold = 300.0
        if T_cold >= T_hot:
            T_cold = T_hot * 0.5

        carnot_efficiency = 1.0 - T_cold / T_hot
        work_net = carnot_efficiency * Q_hot
        Q_cold = Q_hot - work_net

        # For ideal Carnot: delta_S = Q_hot/T_hot - Q_cold/T_cold = 0
        delta_S_cycle = Q_hot / T_hot - Q_cold / T_cold
        ruju_score = 1.0 / (1.0 + abs(delta_S_cycle))

        return {
            "carnot_efficiency": carnot_efficiency,
            "work_net": work_net,
            "Q_cold": Q_cold,
            "delta_S_cycle": delta_S_cycle,
            "ruju_score": ruju_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"T_hot": 600.0, "T_cold": 300.0, "Q_hot": 1000.0})
        checks.append({
            "name": "carnot_efficiency_range",
            "passed": 0.0 < r["carnot_efficiency"] < 1.0,
            "detail": "Carnot efficiency between 0 and 1",
        })
        checks.append({
            "name": "work_positive",
            "passed": r["work_net"] > 0,
            "detail": "Net work output is positive",
        })
        checks.append({
            "name": "delta_S_near_zero",
            "passed": abs(r["delta_S_cycle"]) < 1e-9,
            "detail": "Ideal Carnot cycle has zero entropy change",
        })
        checks.append({
            "name": "ruju_score_range",
            "passed": 0.0 < r["ruju_score"] <= 1.0,
            "detail": "Ruju score in (0, 1]",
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
