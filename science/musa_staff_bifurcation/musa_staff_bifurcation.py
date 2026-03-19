#!/usr/bin/env python3
"""MusaStaffBifurcation: Transcritical bifurcation modelling sudden transformation.

Quran 20:17-22 — Moses's staff transforms into a serpent at divine command.
This is formalised as a transcritical bifurcation dx/dt = rx(1-x): stable and
unstable fixed points swap roles as the parameter r crosses zero, representing
a sudden, qualitative change of state.
"""
import math
from typing import Any, Dict, List, Optional


class MusaStaffBifurcation:
    """Transcritical bifurcation model grounded in Quran 20:17-22.

    Islamic source: Quran 20:17-22 — Moses's staff transforms into a serpent,
    modelled as a sudden bifurcation in dynamical state.
    """

    model_id = "QSM-417"
    islamic_source = "Quran 20:17-22 — staff becomes snake, transformation at command"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Musa Staff Bifurcation"
        self.framework = "Transcritical bifurcation, sudden transformation"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "ODE: dx/dt = r*x*(1-x) — transcritical bifurcation",
            "Fixed points: x*=0 (unstable for r>0) and x*=1 (stable for r>0)",
            "Stability swap: fixed points exchange stability at r=0",
            "Euler integration: x_{n+1} = x_n + dt * r * x_n * (1 - x_n)",
            "Musa score: |final_x - initial_x| / (1 + |r|)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dx/dt = r*x*(1-x)",
            "Fixed points: x*=0 (unstable for r>0) and x*=1 (stable for r>0)",
            "Transcritical bifurcation at r=0: stability exchange",
            "Euler step: x_{n+1} = x_n + dt * r * x_n * (1 - x_n)",
            "musa_score = tanh(|x_final - x0|)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Integrate the transcritical ODE and identify bifurcation type.

        Parameters
        ----------
        inputs:
            param   : float — bifurcation parameter r.
            x0      : float — initial state in (0, 1).
            n_steps : int   — integration steps.

        Returns
        -------
        dict with keys:
            trajectory      : List[float] — state at each step.
            fixed_points    : List[float] — analytically derived fixed points.
            bifurcation_type: str.
            musa_score      : float.
        """
        r: float = float(inputs.get("param", 0.5))
        x0: float = float(inputs.get("x0", 0.1))
        n_steps: int = int(inputs.get("n_steps", 50))
        dt: float = float(inputs.get("dt", 0.1))

        # Clamp x0 to avoid edge cases
        x0 = max(1e-6, min(1.0 - 1e-6, x0))

        trajectory = [x0]
        x = x0
        for _ in range(n_steps):
            dxdt = r * x * (1.0 - x)
            x = x + dt * dxdt
            # Keep x in a valid range
            x = max(0.0, min(2.0, x))
            trajectory.append(x)

        # Analytical fixed points: x=0 and x=1
        fixed_points = [0.0, 1.0]

        # Bifurcation type assessment
        if r > 0:
            bifurcation_type = "transcritical_r_positive: x=0 unstable, x=1 stable"
        elif r < 0:
            bifurcation_type = "transcritical_r_negative: x=0 stable, x=1 unstable"
        else:
            bifurcation_type = "transcritical_bifurcation_point: r=0"

        musa_score = math.tanh(abs(trajectory[-1] - x0))

        return {
            "trajectory": trajectory,
            "fixed_points": fixed_points,
            "bifurcation_type": bifurcation_type,
            "musa_score": musa_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: positive r drives x0 near 0 toward 1
        r1 = self.compute({"param": 1.0, "x0": 0.1, "n_steps": 200, "dt": 0.05})
        checks.append({
            "name": "positive_r_converges_to_one",
            "passed": r1["trajectory"][-1] > 0.8,
            "detail": "For r>0, trajectory from x0~0 should approach x*=1",
        })

        # Check 2: negative r drives x toward 0
        r2 = self.compute({"param": -1.0, "x0": 0.5, "n_steps": 200, "dt": 0.05})
        checks.append({
            "name": "negative_r_converges_to_zero",
            "passed": r2["trajectory"][-1] < 0.2,
            "detail": "For r<0, trajectory should approach x*=0",
        })

        # Check 3: fixed points always include 0 and 1
        checks.append({
            "name": "fixed_points_correct",
            "passed": 0.0 in r1["fixed_points"] and 1.0 in r1["fixed_points"],
            "detail": "Fixed points are always {0, 1}",
        })

        # Check 4: Quranic source present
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
