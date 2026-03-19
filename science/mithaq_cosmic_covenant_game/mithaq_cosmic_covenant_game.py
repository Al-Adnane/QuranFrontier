#!/usr/bin/env python3
"""MithaqCosmicCovenantGame: Evolutionary game theory of the primordial covenant.

The mithaq (ميثاق) in the Quran refers to the primordial covenant taken from
all human souls (7:172): "Am I not your Lord?" — to which all responded "Yes."
This covenant frames the human condition as a game of faithfulness vs betrayal.

Quran 33:72 describes the trust (amanah) offered to the heavens, earth, and
mountains — all refused — and humankind accepted it (being "zaloom jahool":
unjust and ignorant). This module models the covenant using evolutionary game
theory with replicator dynamics: cooperators (covenant-fulfillers) compete
against defectors (covenant-breakers).

Payoff matrix (human player perspective):
  C-C: (salvation, reward) = 3
  C-D: (loss, betrayal)    = -1
  D-C: (worldly gain)      = 5
  D-D: (punishment)        = 0
"""
from typing import Any, Dict, List, Optional
import math


class MithaqCosmicCovenantGame:
    """Evolutionary game theory model of the Quranic mithaq (covenant).

    Islamic source: Quran 7:172 (primordial covenant), 33:72 (trust offered
    to heavens), 4:58 (fulfill trusts/amanah).
    """

    model_id = "QSM-520"
    islamic_source = (
        "Quran 7:172 (primordial covenant), "
        "33:72 (trust offered to heavens), "
        "4:58 (fulfill trusts)"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mithaq Cosmic Covenant Game"
        self.framework = (
            "Evolutionary game theory, replicator dynamics, "
            "ESS analysis, folk theorem, covenant cooperation"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Payoff matrix: R=CC, S=CD, T=DC, P=DD (cooperator perspective)",
            "Cooperator fitness: f_C = x*R + (1-x)*S",
            "Defector fitness: f_D = x*T + (1-x)*P",
            "Average fitness: f_avg = x*f_C + (1-x)*f_D",
            "Replicator equation: dx/dt = x*(f_C - f_avg)",
            "ESS condition: f_C(x*) = f_D(x*)",
            "Folk theorem: δ ≥ (T-R)/(T-P) for cooperation sustainability",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f_C = x*payoff_CC + (1-x)*payoff_CD",
            "f_D = x*payoff_DC + (1-x)*payoff_DD",
            "dx/dt = x*(f_C - f_avg)  (replicator dynamics)",
            "ESS: f_C(x*) = f_D(x*)  →  x* = (P-S)/((T-S)-(R-P)) if valid",
            "Folk theorem threshold: δ* = (T-R)/(T-P)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def _replicator_step(self, x: float, r: float, s: float,
                          t: float, p: float) -> float:
        """One step of the continuous replicator equation (Euler discretisation).

        dx/dt = x * (f_C - f_avg)
        f_C   = x*R + (1-x)*S
        f_D   = x*T + (1-x)*P
        f_avg = x*f_C + (1-x)*f_D
        """
        x = max(0.0, min(1.0, x))
        f_c = x * r + (1.0 - x) * s
        f_d = x * t + (1.0 - x) * p
        f_avg = x * f_c + (1.0 - x) * f_d
        dx_dt = x * (f_c - f_avg)
        return dx_dt

    def _find_ess(self, r: float, s: float, t: float, p: float) -> Optional[float]:
        """Find interior ESS x* where f_C(x*) = f_D(x*).

        f_C = x*R + (1-x)*S
        f_D = x*T + (1-x)*P
        x*(R-S) + S = x*(T-P) + P
        x*(R-S-T+P) = P - S
        x* = (P-S) / (R-S-T+P)  if denominator != 0
        """
        denom = (r - s - t + p)
        if abs(denom) < 1e-12:
            return None
        x_star = (p - s) / denom
        if 0.0 < x_star < 1.0:
            return x_star
        return None

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run evolutionary game theory simulation of the mithaq.

        Parameters
        ----------
        inputs:
            pop_size           : int   — population size (default 100).
            cooperator_fraction: float — initial fraction of cooperators (default 0.6).
            payoff_CC          : float — cooperator vs cooperator payoff (default 3).
            payoff_CD          : float — cooperator vs defector payoff (default -1).
            payoff_DC          : float — defector vs cooperator payoff (default 5).
            payoff_DD          : float — defector vs defector payoff (default 0).
            generations        : int   — number of replicator steps (default 20).

        Returns
        -------
        dict with keys:
            cooperation_trajectory : list of cooperator fractions over generations.
            final_cooperation      : x at end of simulation.
            ess_point              : interior ESS x* (None if none exists).
            folk_theorem_threshold : δ* = (T-R)/(T-P).
            converged_to_full_coop : bool — x_final > 0.95.
            converged_to_defection : bool — x_final < 0.05.
            fitness_cooperators    : f_C at final x.
            fitness_defectors      : f_D at final x.
        """
        pop_size: int = max(2, int(inputs.get("pop_size", 100)))
        x0: float = max(0.0, min(1.0, float(inputs.get("cooperator_fraction", 0.6))))
        R: float = float(inputs.get("payoff_CC", 3))
        S: float = float(inputs.get("payoff_CD", -1))
        T: float = float(inputs.get("payoff_DC", 5))
        P: float = float(inputs.get("payoff_DD", 0))
        generations: int = max(1, int(inputs.get("generations", 20)))

        # Euler integration of replicator dynamics with step size dt=0.1
        dt = 0.1
        x = x0
        trajectory: List[float] = [x]

        for _ in range(generations):
            dx_dt = self._replicator_step(x, R, S, T, P)
            x = max(0.0, min(1.0, x + dt * dx_dt))
            trajectory.append(x)

        final_x = trajectory[-1]

        # ESS analysis
        ess = self._find_ess(R, S, T, P)

        # Folk theorem threshold δ* = (T-R)/(T-P)
        if abs(T - P) > 1e-12:
            folk_threshold = (T - R) / (T - P)
        else:
            folk_threshold = float("inf")

        # Final fitnesses
        f_c_final = final_x * R + (1.0 - final_x) * S
        f_d_final = final_x * T + (1.0 - final_x) * P

        return {
            "cooperation_trajectory": trajectory,
            "final_cooperation": final_x,
            "ess_point": ess,
            "folk_theorem_threshold": folk_threshold,
            "converged_to_full_coop": final_x > 0.95,
            "converged_to_defection": final_x < 0.05,
            "fitness_cooperators": f_c_final,
            "fitness_defectors": f_d_final,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: trajectory length = generations + 1
        r = self.compute({"cooperator_fraction": 0.6, "generations": 20})
        checks.append({
            "name": "trajectory_length",
            "passed": len(r["cooperation_trajectory"]) == 21,
            "detail": "Trajectory has generations+1 entries",
        })

        # Check 2: final cooperation in [0, 1]
        checks.append({
            "name": "cooperation_range",
            "passed": 0.0 <= r["final_cooperation"] <= 1.0,
            "detail": "Cooperator fraction is in [0,1]",
        })

        # Check 3: all-defector initial state stays at 0 if T > P (defection dominant)
        r_all_d = self.compute({
            "cooperator_fraction": 0.0, "payoff_CC": 3, "payoff_CD": -1,
            "payoff_DC": 5, "payoff_DD": 0, "generations": 10
        })
        checks.append({
            "name": "defection_absorbing_state",
            "passed": r_all_d["final_cooperation"] < 1e-10,
            "detail": "All-defector population stays at defection",
        })

        # Check 4: folk theorem threshold is positive for T > R > P > S
        checks.append({
            "name": "folk_threshold_positive",
            "passed": r["folk_theorem_threshold"] > 0,
            "detail": "Folk theorem discount threshold is positive",
        })

        # Check 5: Islamic source present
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
