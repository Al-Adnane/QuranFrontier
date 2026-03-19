#!/usr/bin/env python3
"""AlJabbarRestoringForce: Al-Jabbar as restoring force in broken systems.

Al-Jabbar (الجبار) — The Compeller/Restorer — appears in Al-Hashr:23. The root
jabr (جبر) means bone-setting or restoration (whence 'algebra'). This model
formalises Al-Jabbar as a spring-like restoring force F = -k*(x - x_eq) that
returns broken or displaced systems to the divine equilibrium x_eq.
"""
from typing import Any, Dict, List, Optional
import math


class AlJabbarRestoringForce:
    """Restoring force model of divine compulsion/restoration (Al-Jabbar).

    Islamic source: Quran Al-Hashr:23
    ('Al-Malik Al-Quddus Al-Salam Al-Mu'min Al-Muhaymin Al-'Aziz Al-Jabbar').
    """

    model_id = "QSM-581"
    islamic_source = "Quran Al-Hashr:23 ('Al-Jabbar Al-Mutakabbir')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Jabbar Restoring Force"
        self.framework = "Restoring force, Hooke's law, algebra of restoration, equilibrium"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Restoring force: F_jabr = -k * (x - x_eq)",
            "Equilibrium: x_eq = divine order, F = 0 at x = x_eq",
            "Potential energy: V(x) = 0.5 * k * (x - x_eq)^2",
            "Oscillation: x(t) = x_eq + A*cos(omega*t + phi), omega = sqrt(k/m)",
            "Jabr (algebra): setting broken bones = minimising (x - x_eq)^2",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F = -k * (x - x_eq)",
            "V(x) = 0.5 * k * (x - x_eq)^2",
            "omega = sqrt(k / m)",
            "x(t) = x_eq + A * cos(omega*t + phi)",
            "Energy: E = 0.5*k*A^2 = kinetic + potential",
        ]

    def _restoring_force(self, x: float, x_eq: float, k: float) -> float:
        """Hooke's law restoring force."""
        return -k * (x - x_eq)

    def _potential_energy(self, x: float, x_eq: float, k: float) -> float:
        """Potential energy V = 0.5*k*(x-x_eq)^2."""
        return 0.5 * k * (x - x_eq) ** 2

    def _oscillation(self, t: float, x_eq: float, amplitude: float,
                     omega: float, phi: float = 0.0) -> float:
        """x(t) = x_eq + A*cos(omega*t + phi)."""
        return x_eq + amplitude * math.cos(omega * t + phi)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute restoring force and restoration dynamics.

        Parameters
        ----------
        inputs:
            x        : float — current displaced state (default 2.0).
            x_eq     : float — equilibrium (divine order, default 0.0).
            k        : float — stiffness/compulsion coefficient (default 1.0).
            mass     : float — system mass (default 1.0).
            t        : float — time (default 1.0).
            amplitude: float — initial displacement amplitude (default 2.0).

        Returns
        -------
        dict with keys:
            restoring_force  : F = -k*(x - x_eq).
            potential_energy : V(x).
            omega            : natural frequency sqrt(k/m).
            x_at_t           : oscillation position at time t.
            is_restored      : True if |x - x_eq| < 0.1.
        """
        x: float = float(inputs.get("x", 2.0))
        x_eq: float = float(inputs.get("x_eq", 0.0))
        k: float = float(inputs.get("k", 1.0))
        mass: float = float(inputs.get("mass", 1.0))
        t: float = float(inputs.get("t", 1.0))
        amplitude: float = float(inputs.get("amplitude", 2.0))

        if k <= 0:
            k = 1.0
        if mass <= 0:
            mass = 1.0

        force = self._restoring_force(x, x_eq, k)
        potential = self._potential_energy(x, x_eq, k)
        omega = math.sqrt(k / mass)
        x_t = self._oscillation(t, x_eq, amplitude, omega)
        is_restored = abs(x - x_eq) < 0.1

        return {
            "restoring_force": force,
            "potential_energy": potential,
            "omega": omega,
            "x_at_t": x_t,
            "is_restored": is_restored,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"x": 3.0, "x_eq": 0.0, "k": 2.0})
        checks.append({
            "name": "restoring_force_toward_eq",
            "passed": r["restoring_force"] < 0,
            "detail": "Restoring force is negative when x > x_eq",
        })
        checks.append({
            "name": "potential_positive",
            "passed": r["potential_energy"] > 0,
            "detail": "Potential energy is positive away from equilibrium",
        })
        # At equilibrium, force = 0
        r_eq = self.compute({"x": 0.0, "x_eq": 0.0, "k": 1.0})
        checks.append({
            "name": "zero_force_at_eq",
            "passed": abs(r_eq["restoring_force"]) < 1e-12,
            "detail": "No restoring force at equilibrium",
        })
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
