#!/usr/bin/env python3
"""NafsStageBifurcation: Nafs spiritual stages as a bifurcating dynamical system.

The seven stages of the nafs — from ammara (commanding evil) to kamila
(perfected) — are mapped to the stable equilibria of a double-well potential.
The bifurcation parameter μ represents spiritual development: negative μ
corresponds to a single disordered equilibrium, positive μ splits into two
stable attractors (lower/higher nafs).
"""
from typing import Any, Dict, List, Optional
import math


class NafsStageBifurcation:
    """Bifurcation-theory model of the seven Islamic nafs stages."""

    model_id = "QSM-253"
    islamic_source = (
        "Quran 12:53 (nafs ammara), 75:2 (nafs lawwama), 89:27 (nafs mutma'inna); "
        "Al-Ghazali Ihya on 7 nafs stages"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    STAGE_NAMES: Dict[int, str] = {
        -3: "ammara",
        -2: "lawwama",
        -1: "mulhama",
        0: "mutma'inna",
        1: "radiyya",
        2: "mardiyya",
        3: "kamila",
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nafs Stages Bifurcation"
        self.framework = "Bifurcation theory, double-well potential, multi-stable dynamical system"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Double-well potential: V(x) = x⁴/4 - μx²/2",
            "Gradient flow: dx/dt = -dV/dx = μx - x³",
            "Bifurcation at μ = 0: pitchfork bifurcation",
            "Stable equilibria: x* = ±√μ for μ > 0; x* = 0 for μ < 0",
            "7 discrete nafs stages mapped to integer range [-3, 3]",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "V(x) = x⁴/4 - μx²/2",
            "dx/dt = -dV/dx = μx - x³",
            "Equilibria: x*=0 (μ<0), x*=±√μ (μ>0)",
            "Stage = round(clip(x, -3, 3))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Integrate the nafs dynamical system and determine final spiritual stage.

        Parameters
        ----------
        inputs:
            spiritual_param : float — bifurcation parameter μ (default 1.0).
            initial_state   : float — initial nafs position x₀ (default -2.0).
            n_steps         : int   — integration steps (default 100).

        Returns
        -------
        dict with keys:
            trajectory        : List[float] — sampled positions.
            final_stage       : str — integer stage as string.
            stage_name        : str — named nafs stage.
            bifurcation_points: List[float].
            spiritual_param   : float.
            nafs_score        : float in [0, 1].
        """
        mu: float = float(inputs.get("spiritual_param", 1.0))
        x0: float = float(inputs.get("initial_state", -2.0))
        n_steps: int = int(inputs.get("n_steps", 100))
        dt: float = 0.05

        x = x0
        trajectory = [x0]
        for step in range(1, n_steps + 1):
            dx = (mu * x - x ** 3) * dt
            x += dx
            x = max(-3.0, min(3.0, x))
            if step % 10 == 0:
                trajectory.append(x)

        final_x = trajectory[-1]
        final_stage_int = int(round(max(-3.0, min(3.0, final_x))))
        stage_name = self.STAGE_NAMES[final_stage_int]

        bifurcation_points = [0.0] if mu > 0 else []
        nafs_score = (final_x + 3.0) / 6.0

        return {
            "trajectory": trajectory,
            "final_stage": str(final_stage_int),
            "stage_name": stage_name,
            "bifurcation_points": bifurcation_points,
            "spiritual_param": mu,
            "nafs_score": nafs_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "nafs_score_range",
            "passed": 0.0 <= result["nafs_score"] <= 1.0,
            "detail": "Nafs score is in [0, 1]",
        })

        result_pos = self.compute({"spiritual_param": 2.0, "initial_state": 0.5})
        checks.append({
            "name": "positive_mu_positive_state",
            "passed": float(result_pos["final_stage"]) > 0,
            "detail": "Positive μ drives nafs toward positive stage from x0=0.5",
        })

        checks.append({
            "name": "stage_name_valid",
            "passed": result["stage_name"] in self.STAGE_NAMES.values(),
            "detail": "Stage name is one of the 7 recognised nafs stages",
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
