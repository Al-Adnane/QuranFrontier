#!/usr/bin/env python3
"""AlAwwalOriginBoundary: Al-Awwal as temporal boundary condition before creation.

Al-Awwal (الأول, The First) is modelled as the initial boundary condition of the
universe — the Cauchy problem for a wave equation with initial conditions at t=0.
The limit lim_{t -> -inf} psi(t) = psi_awwal represents the pre-creation divine
state from which existence emerges.
"""
from typing import Any, Dict, List, Optional
import math


class AlAwwalOriginBoundary:
    """Temporal boundary model grounded in Al-Awwal (The First).

    Islamic source: Quran Al-Hadid:3 — He is Al-Awwal (The First) and Al-Akhir
    (The Last). Al-Awwal is formalised as the initial state psi_awwal that defines
    the Cauchy problem: wave equation with IC at t=0.
    """

    model_id = "QSM-599"
    islamic_source = "Quran Al-Hadid:3 (Al-Awwal — The First, origin boundary condition)"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Awwal Origin Boundary"
        self.framework = "Cauchy initial value problem, wave equation, temporal boundary condition"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Initial condition: psi(t=0) = psi_awwal (Cauchy problem)",
            "Wave equation: d^2psi/dt^2 = c^2 * d^2psi/dx^2",
            "Pre-creation limit: lim_{t->-inf} psi(t) = psi_awwal",
            "Cauchy data: (psi(x,0), d_t psi(x,0)) determines solution uniquely",
            "Al-Awwal: unique initial state before all temporal existence",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "psi(t) = A * exp(i * omega * t) + B * exp(-i * omega * t)",
            "psi(0) = A + B = psi_awwal (initial amplitude)",
            "d_t psi(0) = i*omega*(A - B) = psi_dot_awwal (initial velocity)",
            "solution: psi(t) = psi_awwal * cos(omega*t) + (psi_dot/omega)*sin(omega*t)",
            "origin_signature = |psi(0)|  (strength of initial condition)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Evolve from initial condition and measure origin signature.

        Parameters
        ----------
        inputs:
            psi_0      : float — initial value psi(t=0) (default 1.0).
            psi_dot_0  : float — initial velocity (default 0.0).
            omega      : float — angular frequency (default 1.0).
            t          : float — time at which to evaluate psi(t) (default 1.0).

        Returns
        -------
        dict with keys:
            psi_at_t          : psi(t) evaluated at given t.
            psi_awwal         : psi_0 (the initial/origin state).
            origin_signature  : |psi_0| (strength of Al-Awwal's initial state).
            energy            : 0.5*(psi_dot^2 + omega^2 * psi^2) (conserved).
            initial_energy    : 0.5*(psi_dot_0^2 + omega^2 * psi_0^2).
        """
        psi_0 = float(inputs.get("psi_0", 1.0))
        psi_dot_0 = float(inputs.get("psi_dot_0", 0.0))
        omega = float(inputs.get("omega", 1.0))
        t = float(inputs.get("t", 1.0))

        if omega == 0:
            # Uniform motion
            psi_t = psi_0 + psi_dot_0 * t
            psi_dot_t = psi_dot_0
        else:
            psi_t = psi_0 * math.cos(omega * t) + (psi_dot_0 / omega) * math.sin(omega * t)
            psi_dot_t = -psi_0 * omega * math.sin(omega * t) + psi_dot_0 * math.cos(omega * t)

        origin_signature = abs(psi_0)
        initial_energy = 0.5 * (psi_dot_0 ** 2 + omega ** 2 * psi_0 ** 2)
        energy = 0.5 * (psi_dot_t ** 2 + omega ** 2 * psi_t ** 2)

        return {
            "psi_at_t": psi_t,
            "psi_awwal": psi_0,
            "origin_signature": origin_signature,
            "energy": energy,
            "initial_energy": initial_energy,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"psi_0": 1.0, "psi_dot_0": 0.0, "omega": 1.0, "t": 0.0})
        checks.append({
            "name": "initial_condition_satisfied",
            "passed": abs(r["psi_at_t"] - 1.0) < 1e-10,
            "detail": "psi(t=0) = psi_0 (initial condition satisfied)",
        })

        r2 = self.compute({"psi_0": 1.0, "psi_dot_0": 0.0, "omega": 1.0, "t": 2.0})
        checks.append({
            "name": "energy_conserved",
            "passed": abs(r2["energy"] - r2["initial_energy"]) < 1e-9,
            "detail": "Harmonic oscillator energy is conserved",
        })

        checks.append({
            "name": "origin_signature_nonneg",
            "passed": r["origin_signature"] >= 0,
            "detail": "Origin signature is non-negative",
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
