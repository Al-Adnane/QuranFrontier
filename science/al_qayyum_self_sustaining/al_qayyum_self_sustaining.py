#!/usr/bin/env python3
"""AlQayyumSelfSustaining: Al-Qayyum as autopoietic self-sustaining system.

Al-Qayyum (القيوم) — The Self-Sustaining — denotes the attribute of Allah that
requires no external support while sustaining all else. Modelled here as an
autopoietic system (Maturana-Varela) whose state evolves via a purely
self-referential rule dS/dt = f(S, S), converging to a fixed point S* where
the derivative vanishes.
"""
from typing import Any, Dict, List, Optional
import math


class AlQayyumSelfSustaining:
    """Autopoietic fixed-point model grounded in Al-Qayyum.

    Islamic source: Al-Baqarah 2:255; Al-Imran 3:2
    ('Allah — there is no deity except Him, the Ever-Living, the Sustainer
    of existence.')
    """

    model_id = "QSM-608"
    islamic_source = "Quran 2:255 (Al-Baqarah); 3:2 (Al-Imran)"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Qayyum Self-Sustaining"
        self.framework = (
            "Autopoietic system; self-referential ODE dS/dt = f(S,S); "
            "Maturana-Varela fixed-point convergence"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Self-referential ODE: dS/dt = f(S, S)",
            "Fixed point: S* where f(S*, S*) = 0",
            "Logistic self-map: f(S, S) = r*S*(1 - S)",
            "Lyapunov stability: V(S) = (S - S*)^2, dV/dt <= 0 near S*",
            "Autopoiesis: system produces its own components without external input",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dS/dt = r * S * (1 - S)  [self-referential logistic]",
            "Fixed points: S* = 0 (trivial) and S* = 1 (non-trivial)",
            "Stability: d/dS [r*S*(1-S)] at S*=1 gives -r < 0 (stable for r > 0)",
            "Discrete map: S_{n+1} = S_n + dt * r * S_n * (1 - S_n)",
            "Convergence rate: lambda = -r (eigenvalue at stable fixed point)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate autopoietic convergence to fixed point.

        Parameters
        ----------
        inputs:
            S0  : float — initial state (default 0.1).
            r   : float — self-referential growth rate (default 1.5).
            dt  : float — time step (default 0.05).
            steps: int  — number of iterations (default 200).

        Returns
        -------
        dict with keys:
            final_state      : state after simulation.
            fixed_point      : theoretical fixed point (1.0).
            convergence_error: |final_state - fixed_point|.
            converged        : bool, error < 0.01.
            iterations       : number of steps taken.
        """
        S = float(inputs.get("S0", 0.1))
        r = float(inputs.get("r", 1.5))
        dt = float(inputs.get("dt", 0.05))
        steps = int(inputs.get("steps", 200))
        if r <= 0:
            r = 1.5
        if dt <= 0:
            dt = 0.05

        for _ in range(steps):
            dS = r * S * (1.0 - S)
            S = S + dt * dS
            # clamp to [0,1] to stay physical
            S = max(0.0, min(1.0, S))

        fixed_point = 1.0
        error = abs(S - fixed_point)
        return {
            "final_state": S,
            "fixed_point": fixed_point,
            "convergence_error": error,
            "converged": error < 0.01,
            "iterations": steps,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r1 = self.compute({"S0": 0.05, "r": 2.0, "dt": 0.05, "steps": 300})
        checks.append({
            "name": "convergence_to_fixed_point",
            "passed": r1["converged"],
            "detail": "System converges to S*=1 from S0=0.05",
        })

        r2 = self.compute({"S0": 0.9, "r": 2.0, "dt": 0.05, "steps": 300})
        checks.append({
            "name": "convergence_from_high_state",
            "passed": r2["converged"],
            "detail": "System converges to S*=1 from S0=0.9",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
        })

        checks.append({
            "name": "model_id_correct",
            "passed": self.model_id == "QSM-608",
            "detail": "Model ID matches specification",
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
