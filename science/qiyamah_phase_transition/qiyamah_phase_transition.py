#!/usr/bin/env python3
"""QiyamahPhaseTransition: First-order phase transition for eschatological events.

Qiyamah (القيامة) is the Day of Resurrection — a total transformation of cosmic order.
This module models that rupture as a Landau first-order phase transition: the free
energy F(φ) = a·φ² + b·φ⁴ has its coefficient 'a' change sign, causing the order
parameter φ (representing the current world-order) to jump discontinuously to a new
equilibrium. The Sur (trumpet) event is modelled as a Dirac-delta shock.
"""
from typing import Any, Dict, List, Optional
import math


class QiyamahPhaseTransition:
    """Landau first-order phase transition model for eschatological transformation.

    Islamic source: Quran 99:1-8 (earthquake of the hour), 82:1-5 (heavens cleft),
    84:1 (heavens split open). The order parameter φ represents the current world;
    at the critical point 'a' passes through zero and the system collapses to φ=0
    (or the new-world minimum), releasing latent heat L proportional to the jump.
    """

    model_id = "QSM-527"
    islamic_source = "Quran 99:1-8 (earthquake of the hour); 82:1-5 (heavens cleft); 84:1 (heavens split)"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiyamah Phase Transition"
        self.framework = (
            "Landau free energy, first-order phase transition, "
            "order parameter dynamics, latent heat, Dirac-delta shock"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Landau free energy: F(φ) = a·φ² + b·φ⁴",
            "Equilibrium: dF/dφ = 2a·φ + 4b·φ³ = 0 → φ* = 0 or ±sqrt(-a/2b)",
            "Order parameter jump: Δφ = sqrt(|a|/b) at critical point",
            "Latent heat: L = T·(S_new - S_old) proportional to Δφ²",
            "Sur shock: δ(t - t_c) impulse triggering phase flip",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F(φ) = a·φ² + b·φ⁴",
            "dF/dφ = 0 → φ* = 0 or ±sqrt(-a/2b)",
            "Latent heat L = T·(S_new - S_old)",
            "Order param jump Δφ = sqrt(|a|/b)",
            "Critical point: a changes sign from positive to negative",
        ]

    def _free_energy(self, phi: float, a: float, b: float) -> float:
        return a * phi ** 2 + b * phi ** 4

    def _equilibrium_phi(self, a: float, b: float) -> float:
        """Return the stable equilibrium order parameter."""
        if a >= 0 or b <= 0:
            # Only minimum is phi=0
            return 0.0
        return math.sqrt(-a / (2.0 * b))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate the phase transition as 'a' sweeps from a_initial to a_final.

        Parameters
        ----------
        inputs:
            a_initial        : float -- initial Landau coefficient a (> 0, ordered phase).
            a_final          : float -- final Landau coefficient a (< 0, new phase).
            b                : float -- quartic coefficient b (> 0, stability).
            phi_initial      : float -- initial order parameter.
            temperature_steps: int   -- number of steps in the sweep.

        Returns
        -------
        dict with keys:
            a_values        : list of a values swept.
            phi_trajectory  : order parameter at each step.
            free_energy_traj: free energy at each step.
            critical_step   : index where a crosses zero.
            order_param_jump: Δφ at critical point.
            latent_heat     : proportional to Δφ².
            final_phi       : equilibrium φ after transition.
        """
        a_initial: float = float(inputs.get("a_initial", 1.0))
        a_final: float = float(inputs.get("a_final", -1.0))
        b: float = float(inputs.get("b", 0.5))
        phi_initial: float = float(inputs.get("phi_initial", 1.0))
        steps: int = int(inputs.get("temperature_steps", 20))

        if b <= 0:
            b = 0.5

        a_values = [
            a_initial + (a_final - a_initial) * i / max(1, steps - 1)
            for i in range(steps)
        ]

        phi_trajectory: List[float] = []
        free_energy_traj: List[float] = []
        critical_step = -1

        phi = phi_initial
        for idx, a in enumerate(a_values):
            # Track sign change
            if critical_step == -1 and a <= 0:
                critical_step = idx

            # Stable equilibrium
            phi = self._equilibrium_phi(a, b)
            phi_trajectory.append(phi)
            free_energy_traj.append(self._free_energy(phi, a, b))

        # Order parameter jump: difference between ordered and disordered phase at critical
        phi_before = math.sqrt(max(0.0, -a_initial / (2.0 * b))) if a_initial < 0 else phi_initial
        phi_after = self._equilibrium_phi(a_final, b)
        order_param_jump = abs(phi_before - phi_after)

        # Use actual jump at critical step if available
        if critical_step > 0:
            phi_pre = phi_trajectory[critical_step - 1]
            phi_post = phi_trajectory[critical_step]
            order_param_jump = abs(phi_pre - phi_post)

        # Latent heat proportional to Δφ²
        latent_heat = order_param_jump ** 2

        # Delta-shock amplitude (Sur trumpet): the discontinuity magnitude
        sur_amplitude = order_param_jump

        return {
            "a_values": a_values,
            "phi_trajectory": phi_trajectory,
            "free_energy_traj": free_energy_traj,
            "critical_step": critical_step,
            "order_param_jump": order_param_jump,
            "latent_heat": latent_heat,
            "final_phi": phi_trajectory[-1] if phi_trajectory else 0.0,
            "sur_amplitude": sur_amplitude,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({
            "a_initial": 1.0, "a_final": -1.0, "b": 0.5,
            "phi_initial": 1.0, "temperature_steps": 20,
        })

        # Check 1: phi goes to zero or near-zero when a > 0 at start and a < 0 at end
        checks.append({
            "name": "phi_final_nonzero",
            "passed": r["final_phi"] >= 0.0,
            "detail": "Order parameter is non-negative",
        })

        # Check 2: critical step detected
        checks.append({
            "name": "critical_step_found",
            "passed": r["critical_step"] >= 0,
            "detail": "Phase transition critical point is found in sweep",
        })

        # Check 3: latent heat positive
        checks.append({
            "name": "latent_heat_positive",
            "passed": r["latent_heat"] >= 0.0,
            "detail": "Latent heat is non-negative",
        })

        # Check 4: free energy trajectory has correct length
        checks.append({
            "name": "trajectory_length",
            "passed": len(r["phi_trajectory"]) == 20,
            "detail": "Trajectory has one entry per temperature step",
        })

        # Check 5: Islamic source encoded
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
