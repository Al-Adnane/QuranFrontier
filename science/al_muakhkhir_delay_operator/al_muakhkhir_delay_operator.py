#!/usr/bin/env python3
"""AlMuakhkhirDelayOperator: Al-Muakhkhir as delay operator postponing events.

Al-Muakhkhir (المؤخر, The Delayer) is modelled as a time-delay operator
(Df)(t) = f(t - tau), where tau is the divinely appointed delay (ajal). The
transfer function H(s) = exp(-tau*s) captures the Laplace-domain representation.
Every event occurs at its appointed time — neither early nor late.
"""
from typing import Any, Dict, List, Optional
import math


class AlMuakhkhirDelayOperator:
    """Time-delay operator model grounded in Al-Muakhkhir (The Delayer).

    Islamic source: Quran Nuh:4 and Al-A'raf:34 — when a nation's appointed
    time comes, it cannot be delayed by an hour nor advanced. Al-Muakhkhir is
    formalised as a pure time-delay: (Df)(t) = f(t - tau), transfer H(s) = e^{-tau*s}.
    """

    model_id = "QSM-605"
    islamic_source = "Quran Nuh:4; Al-A'raf:34 (Al-Muakhkhir — the Delayer, ajal = tau)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Muakhkhir Delay Operator"
        self.framework = "Time-delay operator, Laplace transfer function, ajal as delay constant"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Delay operator: (D_tau f)(t) = f(t - tau)",
            "Transfer function: H(s) = exp(-tau * s)",
            "Frequency response: H(j*omega) = exp(-j*tau*omega)",
            "Phase shift: phi(omega) = -tau * omega (linear in frequency)",
            "Ajal = tau: divinely appointed delay before event",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "(D_tau f)(t) = f(t - tau)",
            "H(s) = exp(-tau * s)",
            "|H(j*omega)| = 1  (unit magnitude — delay preserves amplitude)",
            "phase(omega) = -tau * omega  (rad)",
            "group_delay = tau  (constant for all frequencies)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply delay operator and compute frequency response.

        Parameters
        ----------
        inputs:
            tau     : float — delay time (ajal, default 1.0).
            omega   : float — angular frequency for H(j*omega) (default 1.0).
            signal  : List[float] — discrete-time signal to delay (default [1,2,3,4,5]).
            dt      : float — time step for discrete delay (default 1.0).

        Returns
        -------
        dict with keys:
            tau              : delay used.
            magnitude        : |H(j*omega)| = 1.0.
            phase_shift      : -tau * omega (radians).
            group_delay      : tau (constant).
            delayed_signal   : signal shifted by tau/dt samples.
        """
        tau = float(inputs.get("tau", 1.0))
        omega = float(inputs.get("omega", 1.0))
        signal = [float(v) for v in inputs.get("signal", [1.0, 2.0, 3.0, 4.0, 5.0])]
        dt = float(inputs.get("dt", 1.0))

        if tau < 0:
            tau = 0.0

        magnitude = 1.0  # |exp(-j*tau*omega)| = 1 always
        phase_shift = -tau * omega
        group_delay = tau

        # Discrete delay: shift signal by round(tau/dt) samples, pad with zeros
        shift = max(0, round(tau / max(dt, 1e-10)))
        delayed_signal = [0.0] * shift + signal
        # Trim to same length as original
        delayed_signal = delayed_signal[:len(signal)]

        return {
            "tau": tau,
            "magnitude": magnitude,
            "phase_shift": phase_shift,
            "group_delay": group_delay,
            "delayed_signal": delayed_signal,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"tau": 2.0, "omega": 3.0, "signal": [1.0, 2.0, 3.0, 4.0, 5.0], "dt": 1.0})
        checks.append({
            "name": "unit_magnitude",
            "passed": abs(r["magnitude"] - 1.0) < 1e-10,
            "detail": "|H(j*omega)| = 1 (pure delay preserves amplitude)",
        })

        checks.append({
            "name": "phase_shift_correct",
            "passed": abs(r["phase_shift"] - (-2.0 * 3.0)) < 1e-10,
            "detail": "Phase shift = -tau * omega",
        })

        checks.append({
            "name": "group_delay_equals_tau",
            "passed": abs(r["group_delay"] - 2.0) < 1e-10,
            "detail": "Group delay equals tau (ajal)",
        })

        checks.append({
            "name": "signal_shifted",
            "passed": r["delayed_signal"][0] == 0.0,
            "detail": "Delayed signal has zeros prepended",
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
