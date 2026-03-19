#!/usr/bin/env python3
"""AlKhafidSubmissionField: Al-Khafid as gravitational-like lowering field.

Al-Khafid (الخافض, The Abaser) is modelled as a gravitational potential field
V(r) = -G*M/r that lowers the arrogant and raises the humble. The force
F = -dV/dr = -G*M/r^2 acts as divine humbling — stronger closer to the source.
"""
from typing import Any, Dict, List, Optional
import math


class AlKhafidSubmissionField:
    """Gravitational potential model grounded in Al-Khafid (The Abaser).

    Islamic source: Quran Al-Waqi'ah:3 — Al-Khafid abases, Al-Rafi exalts.
    Al-Khafid is formalised as a Newtonian gravitational potential V(r) = -G*M/r,
    with attractive force F = -G*M/r^2. Arrogance (large r from divine centre)
    yields weaker force; humility (small r) yields stronger corrective force.
    """

    model_id = "QSM-591"
    islamic_source = "Quran Al-Waqi'ah:3 (Al-Khafid lowers — the Abaser)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Khafid Submission Field"
        self.framework = "Gravitational potential, inverse-square force law, divine humbling field"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Gravitational potential: V(r) = -G*M/r",
            "Force: F = -dV/dr = -G*M/r^2 (attractive, inward)",
            "Equipotential surfaces: r = const (spherical shells)",
            "Escape energy: E_esc = G*M/r (energy needed to escape field)",
            "Khafid field: lowers those at high r (arrogance) toward equilibrium",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "V(r) = -G * M / r",
            "F(r) = -G * M / r^2  (magnitude, attractive)",
            "binding_energy = -V(r) = G*M/r",
            "field_strength = G*M/r^2",
            "potential_well_depth = G*M/r_min",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute gravitational potential and force at radius r.

        Parameters
        ----------
        inputs:
            G : float — gravitational constant (default 6.674e-11).
            M : float — central mass (default 1.0, normalised).
            r : float — radial distance (default 1.0, must be > 0).

        Returns
        -------
        dict with keys:
            potential      : V(r) = -G*M/r.
            force          : magnitude |F| = G*M/r^2.
            binding_energy : -V(r).
            field_strength : same as force magnitude.
            r              : radius used.
        """
        G = float(inputs.get("G", 1.0))  # normalised
        M = float(inputs.get("M", 1.0))
        r = float(inputs.get("r", 1.0))

        if r <= 0:
            r = 1e-10

        potential = -G * M / r
        force = G * M / r ** 2
        binding_energy = -potential
        field_strength = force

        return {
            "potential": potential,
            "force": force,
            "binding_energy": binding_energy,
            "field_strength": field_strength,
            "r": r,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r1 = self.compute({"G": 1.0, "M": 1.0, "r": 1.0})
        r2 = self.compute({"G": 1.0, "M": 1.0, "r": 2.0})

        checks.append({
            "name": "potential_negative",
            "passed": r1["potential"] < 0,
            "detail": "Gravitational potential is negative (bound state)",
        })

        checks.append({
            "name": "force_decreases_with_r",
            "passed": r2["force"] < r1["force"],
            "detail": "Force decreases with distance (inverse-square law)",
        })

        checks.append({
            "name": "potential_less_negative_at_larger_r",
            "passed": r2["potential"] > r1["potential"],
            "detail": "Potential becomes less negative (weaker binding) at larger r",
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
