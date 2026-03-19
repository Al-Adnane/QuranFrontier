#!/usr/bin/env python3
"""HimarDonkeyLoadMechanics: Himar (donkey) load mechanics and vocal acoustics.

Himar (حمار) — donkey mentioned in Al-Jumu'ah:5 and Luqman:19. Modelled as
optimal load fraction biomechanics and vocal cord acoustic frequency.
"""
from typing import Any, Dict, List, Optional
import math


class HimarDonkeyLoadMechanics:
    """Load mechanics and vocal acoustics model for the donkey.

    Islamic source: Al-Jumu'ah:5; Luqman:19.
    Framework: Optimal load fraction, joint force analysis, vocal cord vibration.
    """

    model_id = "QSM-636"
    islamic_source = "Quran Al-Jumu'ah:5; Luqman:19"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    G = 9.81

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Himar Donkey Load Mechanics"
        self.framework = "Optimal load fraction, joint stress, vocal cord vibration frequency"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Optimal load: W_load = 0.2 * M_body * g",
            "Joint force: F = (M_body + M_load) * g",
            "Vocal frequency: f = (1/2L) * sqrt(T/mu)",
            "Sound speed in cord: v = sqrt(T/mu)",
            "Bray frequency ~ 500-1500 Hz (fundamental + harmonics)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "W_optimal = 0.2 * M_body * g",
            "F_joint = (M_body + M_load) * g",
            "f = (1 / (2*L)) * sqrt(T / mu_linear)",
            "Overload ratio: r = M_load / W_optimal",
            "Stress: sigma = F / A_joint",
        ]

    def optimal_load_N(self, body_mass_kg: float) -> float:
        """Optimal carry load W_optimal = 0.2 * M * g (N)."""
        return 0.2 * body_mass_kg * self.G

    def joint_force_N(self, body_mass_kg: float, load_mass_kg: float) -> float:
        """Total joint force F = (M_body + M_load) * g (N)."""
        return (body_mass_kg + load_mass_kg) * self.G

    def vocal_frequency(self, length_m: float, tension_N: float,
                        linear_density: float) -> float:
        """Fundamental frequency f = 1/(2L) * sqrt(T/mu) (Hz)."""
        return (1.0 / (2.0 * max(length_m, 1e-6))) * math.sqrt(
            max(tension_N, 0.0) / max(linear_density, 1e-12)
        )

    def overload_ratio(self, load_mass_kg: float, body_mass_kg: float) -> float:
        """Ratio of actual load to optimal load."""
        W_opt = self.optimal_load_N(body_mass_kg)
        W_actual = load_mass_kg * self.G
        return W_actual / max(W_opt, 1e-9)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute donkey load and acoustic parameters.

        Parameters
        ----------
        inputs:
            body_mass_kg      : float — donkey body mass (default 120 kg)
            load_mass_kg      : float — carried load (default 30 kg)
            cord_length_m     : float — vocal cord length (default 0.03 m)
            cord_tension_N    : float — vocal cord tension (default 2.0 N)
            cord_density_kg_m : float — linear density (default 5e-4 kg/m)

        Returns
        -------
        dict with optimal_load_N, joint_force_N, vocal_freq_Hz, overload_ratio.
        """
        M_body = float(inputs.get("body_mass_kg", 120.0))
        M_load = float(inputs.get("load_mass_kg", 30.0))
        L = float(inputs.get("cord_length_m", 0.03))
        T = float(inputs.get("cord_tension_N", 2.0))
        mu = float(inputs.get("cord_density_kg_m", 5e-4))

        W_opt = self.optimal_load_N(M_body)
        F_j = self.joint_force_N(M_body, M_load)
        f = self.vocal_frequency(L, T, mu)
        r = self.overload_ratio(M_load, M_body)

        return {
            "optimal_load_N": W_opt,
            "joint_force_N": F_j,
            "vocal_freq_Hz": f,
            "overload_ratio": r,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Optimal load proportional to body mass
        W1 = self.optimal_load_N(100.0)
        W2 = self.optimal_load_N(200.0)
        checks.append({
            "name": "load_scales_with_mass",
            "passed": abs(W2 / W1 - 2.0) < 0.001,
            "detail": "Optimal load scales linearly with body mass",
        })

        # Joint force > body weight alone
        F = self.joint_force_N(120.0, 30.0)
        F_body = self.joint_force_N(120.0, 0.0)
        checks.append({
            "name": "load_increases_joint_force",
            "passed": F > F_body,
            "detail": "Carrying load increases joint force",
        })

        # Vocal frequency positive
        f = self.vocal_frequency(0.03, 2.0, 5e-4)
        checks.append({
            "name": "vocal_freq_positive",
            "passed": f > 0,
            "detail": "Vocal frequency is positive",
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
