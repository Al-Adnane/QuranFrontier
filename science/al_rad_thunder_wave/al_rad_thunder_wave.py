#!/usr/bin/env python3
"""AlRadThunderWave: Acoustic wave propagation model for Al-Ra'd.

Quran 13:13 describes thunder glorifying Allah's praises and angels doing
likewise. Thunder is fundamentally an acoustic wave — a pressure perturbation
propagating at the speed of sound. This model computes the sinusoidal wave
profile u(x,t) = A*sin(2*pi*f*(x/c - t)) for given amplitude, frequency,
and spatial coordinates.
"""
from typing import Any, Dict, List, Optional
import math


class AlRadThunderWave:
    """Acoustic wave propagation model for thunder/sound.

    Islamic source: Quran 13:13, "thunder glorifies His praises, and the angels too".
    """

    model_id = "QSM-313"
    islamic_source = "Quran 13:13, 'thunder glorifies His praises, and the angels too'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    SPEED_OF_SOUND = 343.0  # m/s at 20°C

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Rad Thunder Wave"
        self.framework = "Wave equation, sinusoidal acoustic propagation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Wave equation: d^2u/dt^2 = c^2 * d^2u/dx^2",
            "Solution: u(x,t) = A * sin(2*pi*f*(x/c - t))",
            "Wave number: k = 2*pi*f/c = 2*pi/lambda",
            "Angular frequency: omega = 2*pi*f",
            "Energy density: E ~ A^2 (proportional to square of amplitude)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "u(x,t) = A * sin(2*pi*f*(x/c - t))  where c=343 m/s",
            "wavelength = c / f",
            "period = 1 / f",
            "energy = 0.5 * A^2 * sum(sin^2) / n  (mean square amplitude)",
            "rad_score = tanh(A * energy / (1 + wavelength))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute acoustic wave profile.

        Parameters
        ----------
        inputs:
            amplitude : float      — wave amplitude A (default 1.0).
            frequency : float      — frequency f in Hz (default 100.0).
            x_values  : list[float] — spatial positions in metres (default 0..10).
            t         : float      — time in seconds (default 0.0).

        Returns
        -------
        dict with keys:
            wave_profile: list  — u(x,t) at each x position.
            wavelength  : float — lambda = c/f in metres.
            period      : float — T = 1/f in seconds.
            energy      : float — mean squared amplitude.
            rad_score   : float — normalised wave intensity measure [0,1].
        """
        amplitude: float = float(inputs.get("amplitude", 1.0))
        frequency: float = float(inputs.get("frequency", 100.0))
        x_values: List[float] = inputs.get("x_values", None)
        t: float = float(inputs.get("t", 0.0))

        if frequency <= 0:
            frequency = 100.0

        if x_values is None or len(x_values) == 0:
            x_values = [i * 0.1 for i in range(11)]

        c = self.SPEED_OF_SOUND
        wavelength = c / frequency
        period = 1.0 / frequency

        wave_profile = [
            amplitude * math.sin(2.0 * math.pi * frequency * (x / c - t))
            for x in x_values
        ]

        energy = sum(v ** 2 for v in wave_profile) / len(wave_profile) if wave_profile else 0.0

        rad_score = math.tanh(amplitude * math.sqrt(energy + 1e-12) / (1.0 + wavelength))

        return {
            "wave_profile": wave_profile,
            "wavelength": wavelength,
            "period": period,
            "energy": energy,
            "rad_score": rad_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"amplitude": 1.0, "frequency": 100.0, "x_values": [0.0, 1.0, 2.0], "t": 0.0})

        checks.append({
            "name": "wavelength_correct",
            "passed": abs(r["wavelength"] - self.SPEED_OF_SOUND / 100.0) < 1e-9,
            "detail": "Wavelength = c/f",
        })
        checks.append({
            "name": "period_correct",
            "passed": abs(r["period"] - 0.01) < 1e-12,
            "detail": "Period = 1/f = 0.01s for 100 Hz",
        })
        checks.append({
            "name": "energy_nonneg",
            "passed": r["energy"] >= 0.0,
            "detail": "Energy is non-negative",
        })
        checks.append({
            "name": "rad_score_range",
            "passed": 0.0 <= r["rad_score"] <= 1.0,
            "detail": "Rad score is in [0,1]",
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
