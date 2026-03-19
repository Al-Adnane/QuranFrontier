#!/usr/bin/env python3
"""FilElephantBiomechanics: Fil (elephant) locomotion biomechanics.

Fil (فيل) — elephants mentioned in Al-Fil:1-5. Modelled via Froude number
gait analysis: elephants always walk (never truly run) due to Froude number
constraints and their mass-scaling stride frequency.
"""
from typing import Any, Dict, List, Optional
import math


class FilElephantBiomechanics:
    """Froude number locomotion model for elephant gait dynamics.

    Islamic source: Al-Fil:1-5.
    Framework: Froude number, gait transitions, allometric scaling of stride frequency.
    """

    model_id = "QSM-633"
    islamic_source = "Quran Al-Fil:1-5"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    G = 9.81  # m/s^2

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Fil Elephant Biomechanics"
        self.framework = "Froude number, gait dynamics, allometric scaling, elephant locomotion"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Froude number: Fr = v^2 / (g * L)",
            "Walk-run transition: Fr ~ 0.5-0.7",
            "Stride frequency: f ~ M^{-0.25} (allometric scaling)",
            "Ground reaction force: F = m * g + m * a_vertical",
            "Elephant: Fr_max ~ 0.4 (never reaches running gait)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Fr = v^2 / (g * L)",
            "Fr < 0.5 -> walking; Fr > 0.7 -> running",
            "f_stride = k * M^{-0.25}",
            "v_max_elephant ~ 7 m/s (fast walk)",
            "elephants always walk (Fr < 0.5 even at max speed)",
        ]

    def froude_number(self, velocity_m_s: float, leg_length_m: float) -> float:
        """Fr = v^2 / (g * L)."""
        return velocity_m_s ** 2 / (self.G * max(leg_length_m, 0.01))

    def gait_type(self, Fr: float) -> str:
        """Classify gait from Froude number."""
        if Fr < 0.5:
            return "walk"
        elif Fr < 0.7:
            return "trot"
        else:
            return "run"

    def stride_frequency(self, mass_kg: float, k: float = 3.0) -> float:
        """Allometric stride frequency f = k * M^{-0.25} (Hz)."""
        return k * (max(mass_kg, 1.0) ** (-0.25))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute elephant gait parameters.

        Parameters
        ----------
        inputs:
            velocity_m_s : float — locomotion speed (default 3.0 m/s)
            leg_length_m : float — shoulder height proxy for leg (default 2.0 m)
            mass_kg      : float — body mass (default 5000 kg)

        Returns
        -------
        dict with froude_number, gait_type, stride_frequency_Hz, is_walking.
        """
        v = float(inputs.get("velocity_m_s", 3.0))
        L = float(inputs.get("leg_length_m", 2.0))
        M = float(inputs.get("mass_kg", 5000.0))

        Fr = self.froude_number(v, L)
        gait = self.gait_type(Fr)
        f = self.stride_frequency(M)

        return {
            "froude_number": Fr,
            "gait_type": gait,
            "stride_frequency_Hz": f,
            "is_walking": gait == "walk",
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Elephant at 3 m/s, leg 2m -> walk
        Fr = self.froude_number(3.0, 2.0)
        checks.append({
            "name": "elephant_walks",
            "passed": self.gait_type(Fr) == "walk",
            "detail": "Elephant at normal speed has walking Froude number",
        })

        # Froude increases with speed
        Fr1 = self.froude_number(1.0, 2.0)
        Fr2 = self.froude_number(5.0, 2.0)
        checks.append({
            "name": "froude_increases_with_speed",
            "passed": Fr2 > Fr1,
            "detail": "Faster speed gives higher Froude number",
        })

        # Stride freq decreases with mass
        f_small = self.stride_frequency(10.0)
        f_large = self.stride_frequency(5000.0)
        checks.append({
            "name": "stride_freq_allometry",
            "passed": f_large < f_small,
            "detail": "Larger animals have lower stride frequency",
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
