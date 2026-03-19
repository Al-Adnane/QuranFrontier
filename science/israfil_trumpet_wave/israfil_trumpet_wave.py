#!/usr/bin/env python3
"""IsrafilTrumpetWave: Sur (trumpet) of Israfil as universal standing wave.

Sur (صور) — trumpet mentioned in Az-Zumar:68 and Al-Haqqah:13. Modelled as
a universal resonance: standing wave frequency, energy quantisation, and
matter-resonance threshold.
"""
from typing import Any, Dict, List, Optional
import math


class IsrafilTrumpetWave:
    """Universal resonance model for the trumpet of Israfil.

    Islamic source: Az-Zumar:68; Al-Haqqah:13.
    Framework: Standing waves, resonance frequency, energy quantisation E = n*h*f.
    """

    model_id = "QSM-648"
    islamic_source = "Quran Az-Zumar:68; Al-Haqqah:13"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    H_PLANCK = 6.626e-34  # J·s
    C_LIGHT = 3e8          # m/s

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Israfil Trumpet Wave"
        self.framework = "Standing wave resonance, energy quantisation, universal frequency"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Standing wave: f_n = n * c / (2L)",
            "Fundamental: f_0 = c / (2L)",
            "Energy quantum: E = n * h * f_0",
            "Resonance condition: L = n * lambda / 2",
            "Wave superposition: amplitude -> infinity at resonance",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f_resonance = c / (2 * L)",
            "E = n * h * f_0",
            "lambda = c / f",
            "Q_factor = f_0 / Delta_f",
            "Resonance amplitude A = A0 * Q",
        ]

    def resonance_frequency(self, L: float, n: int = 1,
                            c: float = None) -> float:
        """Standing wave resonance frequency f_n = n*c/(2L) (Hz)."""
        if c is None:
            c = self.C_LIGHT
        return n * c / (2.0 * max(L, 1e-20))

    def energy_quantum(self, n: int, f: float) -> float:
        """Energy E = n * h * f (J)."""
        return n * self.H_PLANCK * f

    def wavelength(self, f: float, c: float = None) -> float:
        """Wavelength lambda = c / f (m)."""
        if c is None:
            c = self.C_LIGHT
        return c / max(f, 1e-20)

    def quality_factor(self, f0: float, delta_f: float) -> float:
        """Q factor = f0 / Delta_f."""
        return f0 / max(delta_f, 1e-20)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute trumpet wave parameters.

        Parameters
        ----------
        inputs:
            cavity_length_m : float — resonant cavity length (default 1.0 m)
            harmonic_n      : int   — harmonic number (default 1)
            Q_factor        : float — quality factor (default 1e6)

        Returns
        -------
        dict with resonance_freq_Hz, energy_J, wavelength_m, Q_factor.
        """
        L = float(inputs.get("cavity_length_m", 1.0))
        n = int(inputs.get("harmonic_n", 1))
        Q = float(inputs.get("Q_factor", 1e6))

        f0 = self.resonance_frequency(L, n)
        E = self.energy_quantum(n, f0)
        lam = self.wavelength(f0)
        delta_f = f0 / max(Q, 1.0)

        return {
            "resonance_freq_Hz": f0,
            "energy_J": E,
            "wavelength_m": lam,
            "Q_factor": Q,
            "bandwidth_Hz": delta_f,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Frequency increases with harmonic number
        f1 = self.resonance_frequency(1.0, 1)
        f2 = self.resonance_frequency(1.0, 2)
        checks.append({
            "name": "harmonic_frequency_doubles",
            "passed": abs(f2 / f1 - 2.0) < 1e-6,
            "detail": "Second harmonic is twice the fundamental",
        })

        # Energy positive and quantised
        E = self.energy_quantum(1, 1e9)
        checks.append({
            "name": "energy_quantum_positive",
            "passed": E > 0,
            "detail": "Quantum energy is positive",
        })

        # lambda = c/f
        f = 1e9
        lam = self.wavelength(f)
        checks.append({
            "name": "wavelength_c_over_f",
            "passed": abs(lam - self.C_LIGHT / f) < 1e-20,
            "detail": "Wavelength = c/f",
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
