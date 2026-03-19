#!/usr/bin/env python3
"""IstiqamaLyapunovStability: Steadfastness as Lyapunov dynamical stability.

Istiqama (استقامة) — steadfastness on the right path — is formalised as
Lyapunov stability of a dynamical system. A system is istiqama-stable if
perturbations decay to zero, modelled via the Lyapunov function V(x) = ||x||².
The command to 'be steadfast as commanded' corresponds to keeping the
trajectory near a desired equilibrium.
"""
import math
from typing import Any, Dict, List, Optional


def _mat_vec(A: List[List[float]], x: List[float]) -> List[float]:
    """Matrix-vector product Ax for square matrix A."""
    n = len(x)
    return [sum(A[i][j] * x[j] for j in range(n)) for i in range(n)]


def _vec_norm_sq(x: List[float]) -> float:
    return sum(xi * xi for xi in x)


def _eigenvalues_2x2(A: List[List[float]]) -> List[complex]:
    """Eigenvalues of a 2×2 matrix via characteristic polynomial."""
    a, b = A[0][0], A[0][1]
    c, d = A[1][0], A[1][1]
    tr = a + d
    det = a * d - b * c
    disc = tr * tr - 4 * det
    if disc >= 0:
        sq = math.sqrt(disc)
        return [(tr + sq) / 2.0, (tr - sq) / 2.0]
    else:
        sq = math.sqrt(-disc)
        return [complex(tr / 2, sq / 2), complex(tr / 2, -sq / 2)]


class IstiqamaLyapunovStability:
    """Lyapunov stability model grounded in Quran 11:112.

    Islamic source: Quran 11:112 — 'Be steadfast (istaqim) as you were
    commanded, you and those who repented with you, and do not transgress.'
    """

    model_id = "QSM-440"
    islamic_source = (
        "Quran 11:112 — 'Be steadfast (istaqim) as you were commanded'"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Istiqama Lyapunov Stability"
        self.framework = "Lyapunov stability, trajectory on right path"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Linear system: x_{t+1} = A x_t",
            "Lyapunov function: V(x) = x^T P x = ||x||^2 (P = I)",
            "Stability condition: all eigenvalues |λ_i| < 1",
            "Lyapunov decrease: ΔV = V(Ax) - V(x) = x^T(A^TA - I)x",
            "Istiqama score: s = exp(-lyapunov_value / (1 + lyapunov_value))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "x_{t+1} = A x_t  (discrete linear dynamical system)",
            "V(x) = x^T P x > 0  (Lyapunov candidate)",
            "ΔV = V(x_{t+1}) - V(x_t) < 0  (stability condition)",
            "Stable iff max |λ_i(A)| < 1",
            "istiqama_score = exp(-||x_T||^2 / (1 + ||x_0||^2))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate linear system and assess Lyapunov stability.

        Parameters
        ----------
        inputs:
            system_matrix  : list of list of float (n×n, default 2×2)
            initial_state  : list of float (length n)
            n_steps        : int — simulation steps

        Returns
        -------
        dict with keys:
            trajectory     : list of list of float
            is_stable      : bool
            lyapunov_value : float — V(x_final)
            istiqama_score : float
        """
        system_matrix: List[List[float]] = inputs.get(
            "system_matrix", [[0.8, 0.1], [-0.1, 0.8]])
        initial_state: List[float] = list(inputs.get("initial_state", [1.0, 0.5]))
        n_steps: int = int(inputs.get("n_steps", 10))
        n_steps = max(1, n_steps)

        # Validate / reshape system_matrix
        n = len(initial_state)
        if not system_matrix or not isinstance(system_matrix[0], list):
            system_matrix = [[0.8, 0.1], [-0.1, 0.8]]
            if n != 2:
                n = 2
                initial_state = initial_state[:2] + [0.0] * max(0, 2 - len(initial_state))

        n = len(initial_state)

        # Simulate trajectory
        trajectory = [list(initial_state)]
        x = list(initial_state)
        for _ in range(n_steps):
            x = _mat_vec(system_matrix, x)
            trajectory.append(list(x))

        lyapunov_value = _vec_norm_sq(x)

        # Stability check via eigenvalues (only for 2×2)
        if n == 2 and len(system_matrix) == 2:
            eigs = _eigenvalues_2x2(system_matrix)
            is_stable = all(abs(e) < 1.0 for e in eigs)
        else:
            # Fallback: check if norm decreases
            v0 = _vec_norm_sq(initial_state)
            is_stable = lyapunov_value <= v0

        # Istiqama score: how stable the trajectory is
        v0 = _vec_norm_sq(initial_state) + 1e-12
        if is_stable:
            istiqama_score = math.exp(-lyapunov_value / v0)
        else:
            istiqama_score = math.exp(-lyapunov_value / (v0 + lyapunov_value))
        istiqama_score = max(0.0, min(1.0, istiqama_score))

        return {
            "trajectory": trajectory,
            "is_stable": is_stable,
            "lyapunov_value": lyapunov_value,
            "istiqama_score": istiqama_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: stable system → is_stable True
        r1 = self.compute({
            "system_matrix": [[0.5, 0.0], [0.0, 0.5]],
            "initial_state": [1.0, 1.0],
            "n_steps": 5,
        })
        checks.append({
            "name": "stable_system",
            "passed": r1["is_stable"] is True,
            "detail": "Contractive matrix yields stable system",
        })

        # Check 2: unstable system → is_stable False
        r2 = self.compute({
            "system_matrix": [[1.5, 0.0], [0.0, 1.5]],
            "initial_state": [1.0, 1.0],
            "n_steps": 5,
        })
        checks.append({
            "name": "unstable_system",
            "passed": r2["is_stable"] is False,
            "detail": "Expansive matrix yields unstable system",
        })

        # Check 3: istiqama_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["istiqama_score"] <= 1.0,
            "detail": "Istiqama score is in valid range",
        })

        # Check 4: islamic source present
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
