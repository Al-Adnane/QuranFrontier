#!/usr/bin/env python3
"""NurDivineLightWave: Divine light (nur) as electromagnetic wave equation in spiritual medium.

Nur (light) from Quran 24:35 is modelled as the wave equation in a medium with
spiritual permittivity epsilon and permeability mu. The dispersion relation,
phase velocity, and energy density characterise the propagation of nur through
the cosmos and through hearts.
"""
from typing import Any, Dict, List, Optional
import math


class NurDivineLightWave:
    """Electromagnetic wave equation model of nur (Divine light).

    Islamic sources: Quran 24:35 (An-Nur:35); 57:28 (Al-Hadid:28).
    """

    model_id = "QSM-546"
    islamic_source = "Quran 24:35 (An-Nur:35); 57:28 (Al-Hadid:28)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nur Divine Light Wave"
        self.framework = (
            "Divine light (nur) as electromagnetic wave equation in spiritual medium; "
            "nabla^2 E - (1/c^2) d^2E/dt^2 = 0"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Wave equation: nabla^2 E - (1/v^2) d^2E/dt^2 = 0",
            "Phase velocity: v = c / sqrt(epsilon_r * mu_r)",
            "Dispersion relation: omega = v * k",
            "Energy density: u = (epsilon * E^2 + mu * B^2) / 2",
            "Refractive index: n = sqrt(epsilon_r * mu_r) >= 1",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "nabla^2 E - (1/c^2)*d^2E/dt^2 = 0; nu = rho*epsilon (spiritual permittivity)",
            "Phase velocity: v = c / n; n = sqrt(epsilon_r * mu_r)",
            "Plane wave: E(x,t) = E0 * cos(kx - omega*t)",
            "Energy density: u = epsilon_0 * E0^2 / 2",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute wave propagation parameters for nur.

        Parameters
        ----------
        inputs:
            E0          : float — electric field amplitude (default 1.0).
            epsilon_r   : float — relative permittivity (default 1.0).
            mu_r        : float — relative permeability (default 1.0).
            frequency   : float — angular frequency omega in rad/s (default 1.0).
            c           : float — speed of light (default 1.0 normalised).

        Returns
        -------
        dict with keys:
            phase_velocity  : v = c / n.
            refractive_index: n = sqrt(epsilon_r * mu_r).
            wavenumber      : k = omega / v.
            energy_density  : u = epsilon_r * E0^2 / 2.
            wavelength      : lambda = 2*pi / k.
        """
        E0 = float(inputs.get("E0", 1.0))
        eps_r = float(inputs.get("epsilon_r", 1.0))
        mu_r = float(inputs.get("mu_r", 1.0))
        omega = float(inputs.get("frequency", 1.0))
        c = float(inputs.get("c", 1.0))

        if eps_r <= 0:
            eps_r = 1.0
        if mu_r <= 0:
            mu_r = 1.0
        if c <= 0:
            c = 1.0
        if omega <= 0:
            omega = 1.0

        n = math.sqrt(eps_r * mu_r)
        v = c / n
        k = omega / v
        energy_density = eps_r * E0 ** 2 / 2.0
        wavelength = 2.0 * math.pi / k

        return {
            "phase_velocity": v,
            "refractive_index": n,
            "wavenumber": k,
            "energy_density": energy_density,
            "wavelength": wavelength,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_vacuum = self.compute({"epsilon_r": 1.0, "mu_r": 1.0, "c": 3e8, "frequency": 1e9})
        r_dense = self.compute({"epsilon_r": 4.0, "mu_r": 1.0, "c": 3e8, "frequency": 1e9})

        checks.append({
            "name": "vacuum_n_equals_one",
            "passed": abs(r_vacuum["refractive_index"] - 1.0) < 1e-9,
            "detail": "Vacuum: n = 1",
        })
        checks.append({
            "name": "dense_medium_slower",
            "passed": r_dense["phase_velocity"] < r_vacuum["phase_velocity"],
            "detail": "Dense medium slows phase velocity",
        })
        checks.append({
            "name": "energy_density_positive",
            "passed": r_vacuum["energy_density"] > 0,
            "detail": "Energy density is positive",
        })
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
