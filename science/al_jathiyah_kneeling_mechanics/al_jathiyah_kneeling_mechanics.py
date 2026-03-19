#!/usr/bin/env python3
"""AlJathiyahKneelingMechanics: Geometric mechanics of kneeling from Surah Al-Jathiyah.

Surah Al-Jathiyah (45:28) describes the Day of Judgement: 'every nation
kneeling (jathiyah) — every nation called to its record.' This module
formalises the biomechanical physics of kneeling: computing the torque about
the knee joint, the balance point (centre of mass projection), and the
stability of the kneeling posture.
"""
from typing import Any, Dict, List, Optional
import math


_G = 9.81  # gravitational acceleration (m/s²)


class AlJathiyahKneelingMechanics:
    """Biomechanical kneeling model grounded in Surah Al-Jathiyah.

    Islamic source: Quran 45:28, 'every nation kneeling — every nation called
    to its record'.
    """

    model_id = "QSM-345"
    islamic_source = "Quran 45:28 ('every nation kneeling — every nation called to its record')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Jathiyah Kneeling Mechanics"
        self.framework = "Geometric mechanics of kneeling, torque and balance"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Torque: τ = m * g * r * sin(θ)",
            "Lever arm: r = h/2 * sin(θ) (approximate for upper body)",
            "Balance point: x_bal = h/2 * cos(θ) from knee",
            "Stability: S = 1 - |τ| / (m*g*h/2 + 1)",
            "Jathiyah score: tanh(stability * cos(θ/2))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "τ = m * g * r * sin(θ)",
            "r = (height / 2) * sin(θ)",
            "balance_point = (height / 2) * cos(θ)",
            "stability = exp(-|τ| / (m * g * height / 2))",
            "jathiyah_score = stability * cos(θ / 2)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute kneeling mechanics for a body.

        Parameters
        ----------
        inputs:
            body_mass      : float — body mass in kg.
            height         : float — body height in metres.
            kneeling_angle : float — angle of torso from vertical, in degrees.

        Returns
        -------
        dict with keys: torque, balance_point, stability, jathiyah_score.
        """
        mass: float = float(inputs.get("body_mass", 70.0))
        height: float = float(inputs.get("height", 1.75))
        angle_deg: float = float(inputs.get("kneeling_angle", 90.0))

        mass = max(1.0, mass)
        height = max(0.1, height)
        angle_rad = math.radians(angle_deg % 360)

        # Lever arm: half-height projected perpendicularly
        lever_arm = (height / 2.0) * math.sin(angle_rad)

        # Torque about knee joint
        torque = mass * _G * lever_arm

        # Balance point: horizontal projection of CoM from knee
        balance_point = (height / 2.0) * math.cos(angle_rad)

        # Stability: exponential decay with torque magnitude
        max_torque = mass * _G * height / 2.0
        stability = math.exp(-abs(torque) / (max_torque + 1e-9))

        jathiyah_score = stability * abs(math.cos(angle_rad / 2.0))

        return {
            "torque": torque,
            "balance_point": balance_point,
            "stability": stability,
            "jathiyah_score": jathiyah_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r0 = self.compute({"body_mass": 70.0, "height": 1.75, "kneeling_angle": 0.0})
        r90 = self.compute({"body_mass": 70.0, "height": 1.75, "kneeling_angle": 90.0})

        checks.append({
            "name": "torque_positive_at_90",
            "passed": r90["torque"] > 0,
            "detail": "Torque is positive at 90° kneeling angle",
        })
        checks.append({
            "name": "stability_in_range",
            "passed": 0.0 <= r90["stability"] <= 1.0,
            "detail": "Stability in [0, 1]",
        })
        checks.append({
            "name": "upright_has_zero_torque",
            "passed": abs(r0["torque"]) < 1e-9,
            "detail": "Upright posture (0°) has zero torque",
        })
        checks.append({
            "name": "jathiyah_score_non_negative",
            "passed": r90["jathiyah_score"] >= 0.0,
            "detail": "Jathiyah score is non-negative",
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
