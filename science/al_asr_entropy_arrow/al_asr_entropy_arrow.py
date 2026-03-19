#!/usr/bin/env python3
"""AlAsrEntropyArrow: Thermodynamic arrow of time via entropy increase.

Al-Asr (العصر) means time — specifically the afternoon, symbolizing time
slipping away (Quran 103:1-3). This module models the second law of
thermodynamics: entropy always increases, defining the arrow of time.
The inexorable passage of Asr mirrors the irreversible increase of entropy.
"""
from typing import Any, Dict, List, Optional
import math


class AlAsrEntropyArrow:
    """Thermodynamic arrow of time model grounded in the second law.

    Islamic source: Quran 103:1-3, "By time (Asr) — indeed mankind is in loss,
    except those who believe and do good".
    Entropy increases monotonically (dS/dt ≥ 0), defining the irreversible
    arrow of time — just as Asr reminds us that time passes and cannot return.
    """

    model_id = "QSM-403"
    islamic_source = "Quran 103:1-3, 'By time (Asr) — indeed mankind is in loss'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Asr Entropy Arrow"
        self.framework = "Thermodynamic arrow of time, entropy increase"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Second law of thermodynamics: dS/dt ≥ 0",
            "Entropy history: S(t) = S₀ + rate·t (linear production)",
            "Time irreversibility: S(t) ≠ S(-t)",
            "Total entropy increase: ΔS = S(T) - S(0) = rate·T",
            "Boltzmann entropy: S = k_B ln(Ω) for microstates Ω",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dS/dt ≥ 0 (second law)",
            "S(t) = S₀ + rate·t",
            "total_increase = rate × n_steps × dt",
            "time_irreversibility = total_increase / S₀ (relative increase)",
            "asr_score = tanh(total_increase / S₀)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate entropy increase over time.

        Parameters
        ----------
        inputs:
            initial_entropy : float — initial entropy S₀ (default 1.0).
            n_steps         : int   — number of time steps (default 50).
            entropy_rate    : float — dS/dt (default 0.1).

        Returns
        -------
        dict with keys: entropy_history, total_increase, time_irreversibility, asr_score.
        """
        S0 = float(inputs.get("initial_entropy", 1.0))
        n_steps = int(inputs.get("n_steps", 50))
        rate = float(inputs.get("entropy_rate", 0.1))

        if S0 <= 0:
            S0 = 1.0
        if n_steps < 1:
            n_steps = 1
        if rate < 0:
            rate = 0.0  # second law: rate must be >= 0

        dt = 1.0  # time step (normalized)
        entropy_history = [round(S0 + rate * i * dt, 6) for i in range(n_steps + 1)]

        total_increase = entropy_history[-1] - entropy_history[0]
        time_irreversibility = total_increase / S0 if S0 > 0 else 0.0

        asr_score = math.tanh(total_increase / S0) if S0 > 0 else 0.0
        asr_score = max(0.0, min(1.0, asr_score))

        return {
            "entropy_history": entropy_history,
            "total_increase": round(total_increase, 6),
            "time_irreversibility": round(time_irreversibility, 6),
            "asr_score": round(asr_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"initial_entropy": 2.0, "n_steps": 10, "entropy_rate": 0.5})
        checks.append({
            "name": "entropy_monotone_increasing",
            "passed": all(r["entropy_history"][i] <= r["entropy_history"][i+1]
                          for i in range(len(r["entropy_history"])-1)),
            "detail": "Entropy history is monotonically non-decreasing (2nd law)",
        })
        checks.append({
            "name": "total_increase_correct",
            "passed": abs(r["total_increase"] - 5.0) < 0.001,
            "detail": "Total increase = rate × n_steps = 0.5 × 10 = 5.0",
        })
        checks.append({
            "name": "history_length_correct",
            "passed": len(r["entropy_history"]) == 11,
            "detail": "History has n_steps+1 = 11 entries",
        })
        checks.append({
            "name": "asr_score_range",
            "passed": 0.0 <= r["asr_score"] <= 1.0,
            "detail": "Asr score in [0,1]",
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
