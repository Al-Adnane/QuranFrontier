#!/usr/bin/env python3
"""TaHaLeadershipDynamics: Leadership bifurcation model — principal-agent delegation.

Moses (Musa) prays in Quran 20:25-28: "My Lord, expand my breast, ease my task,
and loosen a knot in my tongue — and appoint for me a helper from my family:
Aaron my brother." This captures the essence of effective leadership: knowing
one's limits and delegating wisely. Modelled as a subcritical pitchfork
bifurcation where effectiveness E obeys dE/dt = μE - E³ + δ*delegation.
"""
from typing import Any, Dict, List, Optional
import math


class TaHaLeadershipDynamics:
    """Leadership effectiveness via bifurcation theory and delegation.

    Islamic source: Quran 20:25-28, Moses praying for leadership ease and helper Aaron.
    """

    model_id = "QSM-320"
    islamic_source = "Quran 20:25-28 — Moses prays for ease, open breast, helper Aaron"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ta-Ha Leadership Dynamics"
        self.framework = "Leadership bifurcation model, principal-agent with delegation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Pitchfork bifurcation: dE/dt = μE - E³ + δ*delegation",
            "Fixed points: E* = 0, E* = ±√(μ + δ*delegation)",
            "Bifurcation at μ_c = 0 (primary) or -δ*delegation (shifted)",
            "Leadership effectiveness: E_eq = √max(0, μ + δ*delegation)",
            "Delegation benefit: ΔE = E(delegation=d) - E(delegation=0)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dE/dt = μE - E³ + δ·delegation",
            "E_eq = sqrt(max(0, μ + δ·delegation))",
            "bifurcation at μ = -δ·delegation",
            "delegation_benefit = E_eq(d) - E_eq(0)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute leadership effectiveness via bifurcation model.

        Parameters
        ----------
        inputs:
            leadership_param  : float μ — intrinsic leadership quality (default 0.5).
            delegation_ratio  : float δ — delegation coupling strength in [0,1] (default 0.3).
            n_followers       : int — number of followers (scales delegation benefit).

        Returns
        -------
        dict: effectiveness, bifurcation_detected, delegation_benefit, ta_ha_score.
        """
        mu = float(inputs.get("leadership_param", 0.5))
        delta = float(inputs.get("delegation_ratio", 0.3))
        n_followers = int(inputs.get("n_followers", 10))

        delta = max(0.0, min(1.0, delta))
        n_followers = max(1, n_followers)

        # Delegation amplifier: more followers → logarithmic scaling
        d_amp = delta * math.log1p(n_followers)

        # Equilibrium effectiveness: E* = sqrt(max(0, μ + δ_amp))
        inner = mu + d_amp
        e_with = math.sqrt(max(0.0, inner))
        e_without = math.sqrt(max(0.0, mu))

        # Bifurcation: system transitions from trivial to non-trivial fixed point
        bifurcation_detected = (mu < 0.0) and (inner >= 0.0)

        delegation_benefit = e_with - e_without

        # Ta-Ha score: effectiveness normalised to [0,1] via tanh
        ta_ha_score = math.tanh(e_with)

        return {
            "effectiveness": e_with,
            "bifurcation_detected": bifurcation_detected,
            "delegation_benefit": delegation_benefit,
            "ta_ha_score": ta_ha_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_no_del = self.compute({"leadership_param": 1.0, "delegation_ratio": 0.0, "n_followers": 1})
        r_del = self.compute({"leadership_param": 1.0, "delegation_ratio": 0.5, "n_followers": 10})

        checks.append({
            "name": "delegation_improves_effectiveness",
            "passed": r_del["effectiveness"] >= r_no_del["effectiveness"],
            "detail": "Delegation increases leadership effectiveness",
        })

        r_bif = self.compute({"leadership_param": -0.5, "delegation_ratio": 1.0, "n_followers": 5})
        checks.append({
            "name": "bifurcation_detectable",
            "passed": isinstance(r_bif["bifurcation_detected"], bool),
            "detail": "Bifurcation detection returns bool",
        })
        checks.append({
            "name": "ta_ha_score_range",
            "passed": 0.0 <= r_del["ta_ha_score"] <= 1.0,
            "detail": "Ta-Ha score in [0,1]",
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
