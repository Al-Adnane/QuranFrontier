#!/usr/bin/env python3
"""AlMalikControlTheory: Optimal LQR sovereign control.

Quran 59:23 — Al-Malik, The King/Sovereign. Sovereignty is formalised as
optimal control: the ruler minimises a quadratic cost J = sum(x^2*Q + u^2*R)
by applying the LQR feedback gain K derived from the discrete Riccati equation.
"""
import math
from typing import Any, Dict, List, Optional


class AlMalikControlTheory:
    """LQR optimal control model grounded in Quran 59:23.

    Islamic source: Quran 59:23 — 'Al-Malik — The King/Sovereign.'
    """

    model_id = "QSM-422"
    islamic_source = "Quran 59:23 — 'Al-Malik — The King/Sovereign'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Malik Control Theory"
        self.framework = "Optimal control, LQR (Linear Quadratic Regulator)"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "State space: x_{t+1} = A*x_t + B*u_t  (scalar discrete-time)",
            "LQR cost: J = sum_{t=0}^{T} (Q*x_t^2 + R*u_t^2)",
            "Optimal gain: K = (R + B^2*P)^{-1} * B * A * P",
            "Riccati iteration: P_{t-1} = Q + A^2*P_t - K*B*A*P_t",
            "Optimal control: u* = -K*x",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "u* = -K*x",
            "K = (R + B^2*P)^{-1} * A*B*P",
            "P from discrete algebraic Riccati equation",
            "J = sum(Q*x^2 + R*u^2)",
            "malik_score = tanh(1 / (1 + J/n_steps))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Solve scalar LQR and simulate closed-loop trajectory.

        Parameters
        ----------
        inputs:
            A       : float — system matrix (scalar).
            B       : float — input matrix (scalar).
            Q       : float — state cost weight.
            R       : float — input cost weight.
            x0      : float — initial state.
            n_steps : int   — simulation horizon.

        Returns
        -------
        dict with keys:
            optimal_gain : float — LQR gain K.
            cost         : float — total accumulated cost J.
            trajectory   : List[float] — state trajectory.
            malik_score  : float.
        """
        A: float = float(inputs.get("A", 0.9))
        B: float = float(inputs.get("B", 1.0))
        Q: float = float(inputs.get("Q", 1.0))
        R: float = float(inputs.get("R", 0.1))
        x0: float = float(inputs.get("x0", 5.0))
        n_steps: int = int(inputs.get("n_steps", 20))

        Q = max(1e-9, Q)
        R = max(1e-9, R)

        # Solve discrete algebraic Riccati equation via value iteration
        P = Q  # initial guess
        for _ in range(1000):
            K_iter = (A * B * P) / (R + B ** 2 * P + 1e-12)
            P_new = Q + A ** 2 * P - K_iter * B * A * P
            if abs(P_new - P) < 1e-10:
                P = P_new
                break
            P = P_new
        P = max(0.0, P)

        K = (A * B * P) / (R + B ** 2 * P + 1e-12)

        # Simulate
        x = x0
        trajectory = [x]
        total_cost = 0.0
        for _ in range(n_steps):
            u = -K * x
            total_cost += Q * x ** 2 + R * u ** 2
            x = A * x + B * u
            trajectory.append(x)

        malik_score = math.tanh(1.0 / (1.0 + total_cost / max(n_steps, 1)))

        return {
            "optimal_gain": K,
            "cost": total_cost,
            "trajectory": trajectory,
            "malik_score": malik_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: LQR drives state toward 0
        r1 = self.compute({"A": 0.9, "B": 1.0, "Q": 1.0, "R": 0.1, "x0": 10.0, "n_steps": 50})
        checks.append({
            "name": "lqr_stabilises",
            "passed": abs(r1["trajectory"][-1]) < abs(r1["trajectory"][0]),
            "detail": "LQR control drives the state toward zero",
        })

        # Check 2: optimal_gain > 0
        checks.append({
            "name": "gain_positive",
            "passed": r1["optimal_gain"] > 0,
            "detail": "LQR gain K is positive for positive A, B",
        })

        # Check 3: malik_score in (0, 1)
        checks.append({
            "name": "malik_score_range",
            "passed": 0.0 < r1["malik_score"] < 1.0,
            "detail": "Malik score is a valid normalised measure",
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
