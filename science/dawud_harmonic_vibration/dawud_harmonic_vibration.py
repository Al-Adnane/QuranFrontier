#!/usr/bin/env python3
"""DawudHarmonicVibration: Fourier harmonic synthesis of psalmic sound.

Quran 34:10 — "We bestowed favour on David — mountains and birds joined him
in tasbih." The resonance of creation is modelled as a Fourier series:
f(t) = sum A_n * sin(2*pi*n*f0*t + phi_n). The Dawud score measures
the harmonic richness via spectral power distribution.
"""
import math
from typing import Any, Dict, List, Optional


class DawudHarmonicVibration:
    """Fourier harmonic vibration model grounded in Quran 34:10.

    Islamic source: Quran 34:10 — 'We bestowed favour on David — mountains
    and birds joined him in tasbih.'
    """

    model_id = "QSM-421"
    islamic_source = "Quran 34:10 — 'We bestowed favour on David — mountains and birds joined him in tasbih'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Dawud Harmonic Vibration"
        self.framework = "Harmonic analysis, Fourier series of hymn/psalm structure"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Fourier series: f(t) = sum_{n=1}^{N} A_n * sin(2*pi*n*f0*t + phi_n)",
            "Spectral power: P_n = (A_n)^2 / 2",
            "Total power: P_total = sum_n P_n",
            "Harmonic richness: H = -sum_n (P_n/P_total) * log(P_n/P_total)  (spectral entropy)",
            "Dawud score = tanh(H) * max(A_n) / (total_power + 1)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f(t) = sum_{n=1}^{N} A_n * sin(2*pi*n*f0*t + phi_n)",
            "P_n = A_n^2 / 2",
            "P_total = sum_n P_n",
            "spectral_entropy = -sum_n p_n * log(p_n)  where p_n = P_n / P_total",
            "dawud_score = tanh(spectral_entropy)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesise Fourier harmonics and compute spectral metrics.

        Parameters
        ----------
        inputs:
            frequencies : List[float] — per-harmonic frequencies (Hz).
            amplitudes  : List[float] — per-harmonic amplitudes.
            n_harmonics : int         — number of harmonics to use.

        Returns
        -------
        dict with keys:
            harmonics      : List[dict] — {n, freq, amplitude, power}.
            total_power    : float.
            fundamental_freq: float.
            dawud_score    : float.
        """
        freqs_in: List[float] = inputs.get("frequencies", [220.0, 440.0, 660.0])
        amps_in: List[float] = inputs.get("amplitudes", [1.0, 0.5, 0.25])
        n_harmonics: int = int(inputs.get("n_harmonics", 3))

        n_harmonics = max(1, n_harmonics)

        # Align lists
        freqs = [float(f) for f in freqs_in[:n_harmonics]]
        amps = [float(a) for a in amps_in[:n_harmonics]]

        # Pad if needed
        while len(freqs) < n_harmonics:
            base = freqs[0] if freqs else 220.0
            freqs.append(base * (len(freqs) + 1))
        while len(amps) < n_harmonics:
            amps.append(0.1)

        fundamental_freq = freqs[0] if freqs else 220.0

        harmonics = []
        total_power = 0.0
        for i in range(n_harmonics):
            p = (amps[i] ** 2) / 2.0
            harmonics.append({
                "n": i + 1,
                "freq": freqs[i],
                "amplitude": amps[i],
                "power": p,
            })
            total_power += p

        # Spectral entropy
        if total_power > 1e-12:
            entropy = 0.0
            for h in harmonics:
                pn = h["power"] / total_power
                if pn > 1e-12:
                    entropy -= pn * math.log(pn)
        else:
            entropy = 0.0

        dawud_score = math.tanh(entropy)

        return {
            "harmonics": harmonics,
            "total_power": total_power,
            "fundamental_freq": fundamental_freq,
            "dawud_score": dawud_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: single harmonic -> entropy 0 -> dawud_score ~0
        r1 = self.compute({"frequencies": [440.0], "amplitudes": [1.0], "n_harmonics": 1})
        checks.append({
            "name": "single_harmonic_zero_entropy",
            "passed": abs(r1["dawud_score"]) < 1e-9,
            "detail": "Single harmonic has zero spectral entropy",
        })

        # Check 2: more harmonics -> richer score
        r2 = self.compute({
            "frequencies": [220.0, 440.0, 660.0, 880.0],
            "amplitudes": [1.0, 0.5, 0.25, 0.125],
            "n_harmonics": 4,
        })
        checks.append({
            "name": "multiple_harmonics_nonzero_score",
            "passed": r2["dawud_score"] > 0,
            "detail": "Multiple harmonics yield a positive Dawud score",
        })

        # Check 3: total_power == sum of individual powers
        expected_power = sum(h["power"] for h in r2["harmonics"])
        checks.append({
            "name": "power_sum_consistent",
            "passed": abs(r2["total_power"] - expected_power) < 1e-9,
            "detail": "Total power equals sum of harmonic powers",
        })

        # Check 4: Quranic source present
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
