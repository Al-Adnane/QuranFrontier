#!/usr/bin/env python3
"""TariqPulsatingSignal: Tariq as periodic pulsed electromagnetic signal.

At-Tariq (الطارق) — the night-piercer / pulsar — is modelled as a periodic
Dirac-comb signal: f(t) = A * sum_n delta(t - n*T). Its Fourier transform is
also a Dirac comb with spacing 1/T, encoding the discrete harmonic structure
of a pulsar's spin frequency.
"""
from typing import Any, Dict, List, Optional
import math


class TariqPulsatingSignal:
    """Pulsar periodic-signal model grounded in At-Tariq.

    Islamic source: At-Tariq 86:1-3
    ('By the sky and the night-comer — and what can make you know what is the
    night-comer? It is the piercing star.')
    """

    model_id = "QSM-616"
    islamic_source = "Quran 86:1-3 (At-Tariq)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tariq Pulsating Signal"
        self.framework = (
            "Periodic pulsed signal f(t)=A*sum_n delta(t-nT); "
            "Fourier: F(nu)=(A/T)*sum_n delta(nu-n/T); pulsar timing"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Time-domain Dirac comb: f(t) = A * sum_{n=-inf}^{inf} delta(t - n*T)",
            "Fourier transform: F(nu) = (A/T) * sum_n delta(nu - n/T)",
            "Fundamental frequency: f0 = 1/T",
            "Harmonic series: nu_n = n * f0, n = 1, 2, 3, ...",
            "Pulsar period: P = T (rotation period); P_dot = dP/dt (spin-down)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f(t) = A * sum_n delta(t - n*T)",
            "F(nu) = (A/T) * sum_n delta(nu - n/T)",
            "f0 = 1/T  [fundamental frequency]",
            "harmonic_n = n / T",
            "pulse_count(t_obs) = floor(t_obs / T)",
        ]

    def _sample_pulsar(
        self, amplitude: float, period: float, t_values: List[float], width: float
    ) -> List[float]:
        """Sample a Gaussian-approximated Dirac comb."""
        signal = []
        for t in t_values:
            # Phase of t within period
            phase = (t % period) if period > 0 else 0.0
            # Gaussian pulse near t=0 (mod T)
            pulse = amplitude * math.exp(-0.5 * (phase / width) ** 2)
            signal.append(pulse)
        return signal

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute pulsar signal properties and harmonic spectrum.

        Parameters
        ----------
        inputs:
            amplitude  : float — peak amplitude A (default 1.0).
            period     : float — pulse period T in seconds (default 0.033 s, Crab pulsar).
            t_obs      : float — total observation time (default 1.0 s).
            n_harmonics: int   — harmonics to compute in spectrum (default 5).

        Returns
        -------
        dict with keys:
            fundamental_freq : 1/T in Hz.
            harmonics        : list of harmonic frequencies [f0, 2f0, ..., n*f0].
            pulse_count      : expected pulses in t_obs.
            period           : T used.
            amplitude        : A used.
            spectral_power   : (A/T)^2 — power per harmonic line.
        """
        amplitude: float = float(inputs.get("amplitude", 1.0))
        period: float = float(inputs.get("period", 0.033))
        t_obs: float = float(inputs.get("t_obs", 1.0))
        n_harmonics: int = int(inputs.get("n_harmonics", 5))

        if period <= 0:
            period = 0.033
        if amplitude <= 0:
            amplitude = 1.0

        f0 = 1.0 / period
        harmonics = [n * f0 for n in range(1, n_harmonics + 1)]
        pulse_count = int(t_obs / period)
        spectral_power = (amplitude / period) ** 2

        return {
            "fundamental_freq": f0,
            "harmonics": harmonics,
            "pulse_count": pulse_count,
            "period": period,
            "amplitude": amplitude,
            "spectral_power": spectral_power,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"period": 0.1, "t_obs": 1.0})
        checks.append({
            "name": "fundamental_freq_inverse_period",
            "passed": abs(r1["fundamental_freq"] - 10.0) < 1e-9,
            "detail": "f0 = 1/T = 10 Hz for T=0.1 s",
        })

        checks.append({
            "name": "pulse_count_correct",
            "passed": r1["pulse_count"] == 10,
            "detail": "10 pulses in 1 s with T=0.1 s",
        })

        checks.append({
            "name": "harmonics_ascending",
            "passed": all(
                r1["harmonics"][i] < r1["harmonics"][i + 1]
                for i in range(len(r1["harmonics"]) - 1)
            ),
            "detail": "Harmonic frequencies are strictly increasing",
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
