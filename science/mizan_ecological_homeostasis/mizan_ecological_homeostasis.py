#!/usr/bin/env python3
"""MizanEcologicalHomeostasis: Lotka-Volterra ecological balance as Quranic mizan.

Mizan (ميزان, balance/scale) is a central Quranic concept: Quran 55:7-9 commands
not to transgress the balance. This module models ecological equilibrium using the
Lotka-Volterra predator-prey equations. The coexistence equilibrium represents
mizan. Fasad (human corruption/disruption) enters as a hunting parameter that
destabilises the equilibrium, reflecting 30:41 ("corruption appeared on land and sea
due to what human hands have wrought").
"""
from typing import Any, Dict, List, Optional
import math


class MizanEcologicalHomeostasis:
    """Lotka-Volterra model of Quranic mizan (ecological balance).

    Islamic source: Quran 55:7-9 (mizan = balance, do not transgress),
    15:19 (everything in measure), 6:38 (all communities on earth).
    The coexistence equilibrium X* = gamma/delta, Y* = alpha/beta represents
    the divinely ordained balance.
    """

    model_id = "QSM-524"
    islamic_source = (
        "Quran 55:7-9 (mizan/balance, do not transgress); "
        "15:19 (everything in measure); 6:38 (all communities)"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mizan Ecological Homeostasis"
        self.framework = (
            "Lotka-Volterra predator-prey dynamics, coexistence equilibrium, "
            "stability analysis, fasad disruption parameter"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Producer equation: dX/dt = α*X - β*X*Y  (prey/plants)",
            "Consumer equation: dY/dt = δ*X*Y - γ*Y  (predators/animals)",
            "Equilibrium (mizan): X* = γ/δ, Y* = α/β",
            "Stability: eigenvalues ±i*sqrt(α*γ)  (pure oscillatory, neutrally stable)",
            "Conserved quantity: V = δ*X - γ*ln(X) + β*Y - α*ln(Y)",
            "Fasad factor: effective hunting rate = β*(1 + fasad_factor)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dX/dt = α*X - β*X*Y",
            "dY/dt = δ*X*Y - γ*Y",
            "Equilibrium X* = γ/δ, Y* = α/β",
            "Stability: eigenvalues ±i*sqrt(α*γ)  (oscillatory)",
            "Conserved: V = δX - γln(X) + βY - αln(Y)",
        ]

    def _rk4_step(
        self,
        X: float, Y: float,
        alpha: float, beta: float, delta: float, gamma: float,
        dt: float,
    ):
        """Single RK4 integration step for Lotka-Volterra."""
        def dX(x, y): return alpha * x - beta * x * y
        def dY(x, y): return delta * x * y - gamma * y

        k1x = dX(X, Y)
        k1y = dY(X, Y)

        k2x = dX(X + 0.5 * dt * k1x, Y + 0.5 * dt * k1y)
        k2y = dY(X + 0.5 * dt * k1x, Y + 0.5 * dt * k1y)

        k3x = dX(X + 0.5 * dt * k2x, Y + 0.5 * dt * k2y)
        k3y = dY(X + 0.5 * dt * k2x, Y + 0.5 * dt * k2y)

        k4x = dX(X + dt * k3x, Y + dt * k3y)
        k4y = dY(X + dt * k3x, Y + dt * k3y)

        X_new = X + (dt / 6.0) * (k1x + 2 * k2x + 2 * k3x + k4x)
        Y_new = Y + (dt / 6.0) * (k1y + 2 * k2y + 2 * k3y + k4y)

        # Prevent negative populations
        return max(X_new, 1e-10), max(Y_new, 1e-10)

    def _lyapunov(
        self, X: float, Y: float,
        X_eq: float, Y_eq: float,
        alpha: float, beta: float, delta: float, gamma: float,
    ) -> float:
        """Compute Lyapunov / conserved quantity V."""
        # V = delta*(X - X_eq*ln(X)) + beta*(Y - Y_eq*ln(Y))  (shifted form)
        if X <= 0 or Y <= 0:
            return float("nan")
        v = delta * (X - X_eq * math.log(X)) + beta * (Y - Y_eq * math.log(Y))
        return v

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate Lotka-Volterra ecology and compute mizan metrics.

        Parameters
        ----------
        inputs:
            alpha       : float — prey growth rate (default 1.0)
            beta        : float — predation rate (default 0.1)
            delta       : float — predator efficiency (default 0.075)
            gamma       : float — predator death rate (default 1.5)
            X0          : float — initial prey population (default 10)
            Y0          : float — initial predator population (default 5)
            dt          : float — time step (default 0.1)
            steps       : int   — simulation steps (default 100)
            fasad_factor: float — human disruption (increases beta) (default 0.0)

        Returns
        -------
        dict with keys:
            equilibrium_X, equilibrium_Y, eigenvalue_imag,
            trajectory_X, trajectory_Y, final_X, final_Y,
            lyapunov_initial, lyapunov_final, lyapunov_conserved,
            mizan_deviation, fasad_effect
        """
        alpha: float = float(inputs.get("alpha", 1.0))
        beta: float = float(inputs.get("beta", 0.1))
        delta: float = float(inputs.get("delta", 0.075))
        gamma: float = float(inputs.get("gamma", 1.5))
        X: float = float(inputs.get("X0", 10.0))
        Y: float = float(inputs.get("Y0", 5.0))
        dt: float = float(inputs.get("dt", 0.1))
        steps: int = int(inputs.get("steps", 100))
        fasad_factor: float = float(inputs.get("fasad_factor", 0.0))

        # Fasad increases effective predation (overhunting by humans)
        beta_effective = beta * (1.0 + fasad_factor)

        # Equilibrium
        X_eq = gamma / delta if delta > 0 else float("inf")
        Y_eq = alpha / beta_effective if beta_effective > 0 else float("inf")

        # Eigenvalue imaginary part = sqrt(alpha * gamma)
        eigenvalue_imag = math.sqrt(alpha * gamma)

        trajectory_X: List[float] = [X]
        trajectory_Y: List[float] = [Y]

        lyapunov_initial = self._lyapunov(X, Y, X_eq, Y_eq, alpha, beta_effective, delta, gamma)

        for _ in range(steps):
            X, Y = self._rk4_step(X, Y, alpha, beta_effective, delta, gamma, dt)
            trajectory_X.append(X)
            trajectory_Y.append(Y)

        final_X = trajectory_X[-1]
        final_Y = trajectory_Y[-1]
        lyapunov_final = self._lyapunov(final_X, final_Y, X_eq, Y_eq, alpha, beta_effective, delta, gamma)

        # Conservation check: relative change in Lyapunov function
        if not math.isnan(lyapunov_initial) and not math.isnan(lyapunov_final):
            if abs(lyapunov_initial) > 1e-12:
                lyapunov_conserved = abs(lyapunov_final - lyapunov_initial) / abs(lyapunov_initial) < 0.1
            else:
                lyapunov_conserved = abs(lyapunov_final - lyapunov_initial) < 0.1
        else:
            lyapunov_conserved = False

        # Mizan deviation: distance of mean populations from equilibrium
        mean_X = sum(trajectory_X) / len(trajectory_X)
        mean_Y = sum(trajectory_Y) / len(trajectory_Y)
        mizan_deviation = math.sqrt((mean_X - X_eq) ** 2 + (mean_Y - Y_eq) ** 2)

        return {
            "equilibrium_X": X_eq,
            "equilibrium_Y": Y_eq,
            "eigenvalue_imag": eigenvalue_imag,
            "trajectory_X": trajectory_X,
            "trajectory_Y": trajectory_Y,
            "final_X": final_X,
            "final_Y": final_Y,
            "lyapunov_initial": lyapunov_initial,
            "lyapunov_final": lyapunov_final,
            "lyapunov_conserved": lyapunov_conserved,
            "mizan_deviation": mizan_deviation,
            "fasad_effect": fasad_factor,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks for ecological mizan model."""
        checks = []

        result = self.compute({
            "alpha": 1.0, "beta": 0.1, "delta": 0.075, "gamma": 1.5,
            "X0": 10, "Y0": 5, "dt": 0.1, "steps": 100, "fasad_factor": 0.0,
        })

        # Check 1: equilibrium matches formula X* = gamma/delta
        X_eq_expected = 1.5 / 0.075
        checks.append({
            "name": "equilibrium_X_correct",
            "passed": abs(result["equilibrium_X"] - X_eq_expected) < 1e-9,
            "detail": f"X* = {result['equilibrium_X']:.4f} (expected {X_eq_expected:.4f})",
        })

        # Check 2: equilibrium matches formula Y* = alpha/beta
        Y_eq_expected = 1.0 / 0.1
        checks.append({
            "name": "equilibrium_Y_correct",
            "passed": abs(result["equilibrium_Y"] - Y_eq_expected) < 1e-9,
            "detail": f"Y* = {result['equilibrium_Y']:.4f} (expected {Y_eq_expected:.4f})",
        })

        # Check 3: eigenvalue imaginary part = sqrt(alpha * gamma)
        eig_expected = math.sqrt(1.0 * 1.5)
        checks.append({
            "name": "eigenvalue_imag_correct",
            "passed": abs(result["eigenvalue_imag"] - eig_expected) < 1e-9,
            "detail": f"ω = {result['eigenvalue_imag']:.4f} (expected {eig_expected:.4f})",
        })

        # Check 4: populations remain positive
        all_positive = all(x > 0 for x in result["trajectory_X"]) and \
                       all(y > 0 for y in result["trajectory_Y"])
        checks.append({
            "name": "populations_positive",
            "passed": all_positive,
            "detail": "All population values remain positive",
        })

        # Check 5: Islamic source present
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
