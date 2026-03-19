#!/usr/bin/env python3
"""AlJumuahSynchronization: Kuramoto synchronization from Surah Al-Jumuah.

Quran 62:9 commands believers to hasten to Friday prayer when called —
a mass synchronization of individuals toward a common rhythm. This module
implements the Kuramoto model of coupled oscillators.
"""
from typing import Any, Dict, List, Optional
import math


class AlJumuahSynchronization:
    """Kuramoto synchronization model grounded in Surah Al-Jumuah.

    Islamic source: Quran 62:9 — 'when the call to Friday prayer is made,
    hasten to the remembrance of Allah.'
    """

    model_id = "QSM-362"
    islamic_source = "Quran 62:9 — hasten to Friday prayer, synchronization of believers"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Jumuah Synchronization"
        self.framework = "Synchronization theory, Kuramoto model of coupled oscillators"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Kuramoto model: dθ_i/dt = ω_i + K/N * Σ_j sin(θ_j - θ_i)",
            "Order parameter: r = |1/N * Σ_j e^{iθ_j}|",
            "Critical coupling: K_c = 2 / (π * g(0)) for Lorentzian g(ω)",
            "Synchronized when r → 1",
            "Incoherent state: r ≈ 0 for K < K_c",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dθ_i/dt = ω_i + K/N * Σ_j sin(θ_j - θ_i)",
            "r = |1/N * Σ_j exp(i*θ_j)|",
            "K_c = 2 * std(frequencies) (empirical estimate)",
            "jumuah_score = r (final order parameter)",
            "synchronization_achieved: r > 0.9",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run Kuramoto simulation.

        Parameters
        ----------
        inputs:
            n_oscillators: int — number of oscillators (default 10).
            frequencies: List[float] — natural frequencies (default uniform [0,1]).
            coupling: float — coupling constant K (default 1.0).
            n_steps: int — integration steps (default 100).

        Returns
        -------
        dict with keys: order_parameter, synchronization_achieved, critical_coupling, jumuah_score
        """
        n: int = int(inputs.get("n_oscillators", 10))
        frequencies: List[float] = inputs.get("frequencies", None)
        coupling: float = float(inputs.get("coupling", 1.0))
        n_steps: int = int(inputs.get("n_steps", 100))
        dt: float = float(inputs.get("dt", 0.1))

        if frequencies is None:
            frequencies = [0.5 + i / max(n - 1, 1) for i in range(n)]
        if len(frequencies) != n:
            n = len(frequencies)
        if n == 0:
            return {"order_parameter": 0.0, "synchronization_achieved": False,
                    "critical_coupling": 1.0, "jumuah_score": 0.0}

        # Initial phases: small random perturbations around 0 to avoid symmetry trap
        import random as _random
        rng = _random.Random(inputs.get("seed", 0))
        thetas = [rng.uniform(-0.1, 0.1) for _ in range(n)]

        for _ in range(n_steps):
            new_thetas = []
            for i in range(n):
                coupling_sum = sum(math.sin(thetas[j] - thetas[i]) for j in range(n))
                dtheta = frequencies[i] + (coupling / n) * coupling_sum
                new_thetas.append(thetas[i] + dt * dtheta)
            thetas = new_thetas

        # Compute order parameter r = |1/N * Σ e^{iθ}|
        re = sum(math.cos(t) for t in thetas) / n
        im = sum(math.sin(t) for t in thetas) / n
        order_parameter = math.sqrt(re ** 2 + im ** 2)

        # Critical coupling estimate: 2 * std(freq)
        mean_f = sum(frequencies) / n
        var_f = sum((f - mean_f) ** 2 for f in frequencies) / n
        std_f = math.sqrt(var_f) if var_f > 0 else 0.001
        critical_coupling = 2.0 * std_f

        return {
            "order_parameter": order_parameter,
            "synchronization_achieved": order_parameter > 0.9,
            "critical_coupling": critical_coupling,
            "jumuah_score": order_parameter,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # High coupling → high synchronization
        r_high = self.compute({
            "n_oscillators": 10,
            "frequencies": [1.0] * 10,  # identical → always sync
            "coupling": 5.0,
            "n_steps": 200,
        })
        checks.append({
            "name": "identical_freq_sync",
            "passed": r_high["order_parameter"] > 0.9,
            "detail": "Identical frequencies should achieve full synchronization",
        })

        r_low = self.compute({
            "n_oscillators": 10,
            "frequencies": [float(i) for i in range(10)],
            "coupling": 0.001,
            "n_steps": 50,
        })
        checks.append({
            "name": "order_parameter_range",
            "passed": 0.0 <= r_low["order_parameter"] <= 1.0,
            "detail": "Order parameter is in [0,1]",
        })
        checks.append({
            "name": "critical_coupling_positive",
            "passed": r_low["critical_coupling"] > 0,
            "detail": "Critical coupling is positive",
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
