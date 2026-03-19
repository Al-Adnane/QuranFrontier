#!/usr/bin/env python3
"""
Dhikr Oscillatory Coherence Model (QSM-014)

Mathematical Framework: Kuramoto model of coupled oscillators,
phase synchrony, order parameter.

Application: Modelling dhikr (remembrance of Allah) as a coupled oscillator
synchronisation process. Individual hearts (oscillators) have natural
frequencies; dhikr acts as the coupling that synchronises them toward
coherent phase, achieving the tranquility (itminan) described in Quran 13:28.

Islamic Source:
  Quran 13:28 ("a-la bi-dhikr Allah tatma'inn al-qulub" -- indeed, by the
    remembrance of Allah hearts find peace/rest);
  Quran 33:41-42 ("ya ayyuha alladhina amanu udhkuru Allah dhikran kathiran
    wa sabbihuh bukratan wa asila" -- O believers, remember Allah often);
  Hadith (Bukhari 6407): "the best of deeds is to die while your tongue is
    moist with the remembrance of Allah";
  Al-Ghazali, Ihya 'Ulum al-Din, Book III (dhikr as the heart's sustenance).

Kuramoto model:
  d(theta_i)/dt = omega_i + (K/N) * sum_j sin(theta_j - theta_i)

Order parameter (synchrony measure):
  r * exp(i*psi) = (1/N) * sum_j exp(i*theta_j)
  r in [0,1]: 0 = incoherent, 1 = perfectly synchronised (full dhikr)

Critical coupling K_c = 2 / (pi * g(0)) where g is the frequency distribution.
"""

from typing import Any, Dict, List, Optional
import math


class DhikrOscilatoryCoherence:
    """
    Dhikr (remembrance) modelled as coupled oscillator synchronisation
    via the Kuramoto model.

    Islamic Source: Quran 13:28, 33:41-42; Hadith Bukhari 6407;
    Al-Ghazali, Ihya 'Ulum al-Din, Book III.
    """

    model_id = "QSM-014"
    islamic_source = (
        "Quran 13:28 (a-la bi-dhikr Allah tatma'inn al-qulub), 33:41-42 (udhkuru Allah); "
        "Hadith Bukhari 6407; Al-Ghazali, Ihya 'Ulum al-Din, Book III"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Dhikr Oscillatory Coherence Model"
        self.framework = "Kuramoto Coupled Oscillator Model + Phase Synchrony"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Kuramoto model: N coupled phase oscillators on the circle S^1",
            "Phase dynamics: d(theta_i)/dt = omega_i + (K/N)*sum_j sin(theta_j - theta_i)",
            "Natural frequency distribution g(omega) (here: Lorentzian/Cauchy)",
            "Order parameter: r*exp(i*psi) = (1/N)*sum_j exp(i*theta_j)",
            "Synchrony index r in [0,1]: 0=incoherent, 1=perfectly synchronised",
            "Mean phase: psi = arg((1/N)*sum_j exp(i*theta_j))",
            "Critical coupling K_c = 2/(pi*g(0)) for Lorentzian distribution",
            "Coherence time: tau_c ~ K/(K - K_c) near the phase transition",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Kuramoto ODE: d(theta_i)/dt = omega_i + (K/N)*sum_{j=1}^N sin(theta_j - theta_i)",
            "Order parameter: r = |1/N * sum_j exp(i*theta_j)|",
            "Phase: psi = atan2(Im(sum exp(i*theta_j)), Re(sum exp(i*theta_j)))",
            "Synchrony onset: r > 0 for K > K_c = 2*gamma/(pi) (Lorentzian half-width gamma)",
            "Steady-state r (above K_c): r = sqrt(1 - K_c/K) (mean-field solution)",
            "Phase-locking condition: |omega_i - Omega| <= K*r (oscillator i locks)",
            "Dhikr frequency Omega: mean natural frequency of the ensemble",
            "Synchrony index: S = r^2 (power of coherent oscillation)",
        ]

    def _euler_step(self, phases: List[float], freqs: List[float],
                    K: float, dt: float) -> List[float]:
        """One Euler step of the Kuramoto model."""
        n = len(phases)
        new_phases = []
        for i in range(n):
            coupling = sum(math.sin(phases[j] - phases[i]) for j in range(n))
            dphi = freqs[i] + (K / n) * coupling
            new_phases.append(phases[i] + dt * dphi)
        return new_phases

    def _order_parameter(self, phases: List[float]) -> Dict[str, float]:
        """Compute Kuramoto order parameter r and mean phase psi."""
        n = len(phases)
        if n == 0:
            return {"r": 0.0, "psi": 0.0}
        re = sum(math.cos(p) for p in phases) / n
        im = sum(math.sin(p) for p in phases) / n
        r = math.sqrt(re ** 2 + im ** 2)
        psi = math.atan2(im, re)
        return {"r": r, "psi": psi}

    def _simulate_kuramoto(self, phases: List[float], freqs: List[float],
                           K: float, T: float, dt: float) -> List[float]:
        """
        Simulate Kuramoto dynamics for T time units with step dt.
        Returns final phases.
        """
        n_steps = max(1, int(T / dt))
        current = phases[:]
        for _ in range(n_steps):
            current = self._euler_step(current, freqs, K, dt)
        return current

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute dhikr (remembrance) synchronisation metrics.

        Args:
            inputs: dict with:
                - oscillators (list of dicts with 'frequency' float, 'phase' float):
                  each oscillator's natural frequency and initial phase.
                  Default: 5 oscillators with random-like phases.
                - coupling_strength (float >= 0): K in Kuramoto model.
                  K=0: no coupling; higher K -> more synchrony.
                - simulation_time (float): T for Euler integration, default 10.0.
                - dt (float): time step for Euler method, default 0.1.

        Returns:
            dict with:
                - order_parameter: final r in [0,1]
                - synchrony_index: r^2 (power)
                - coherence_time: estimated from coupling above critical
                - initial_order_parameter: r before simulation
                - final_phases: list of final phases (mod 2pi)
                - critical_coupling: K_c estimate
                - dhikr_score: normalised synchrony as dhikr effectiveness
        """
        if not isinstance(inputs, dict):
            inputs = {}

        raw_oscillators = inputs.get("oscillators", [
            {"frequency": 1.0, "phase": 0.0},
            {"frequency": 1.1, "phase": 0.5},
            {"frequency": 0.9, "phase": 1.0},
            {"frequency": 1.05, "phase": 1.5},
            {"frequency": 0.95, "phase": 2.0},
        ])
        if not isinstance(raw_oscillators, list) or len(raw_oscillators) == 0:
            raw_oscillators = [{"frequency": 1.0, "phase": 0.0}]

        K = float(inputs.get("coupling_strength", 2.0))
        K = max(0.0, K)
        T = float(inputs.get("simulation_time", 10.0))
        dt = float(inputs.get("dt", 0.1))

        phases = []
        freqs = []
        for osc in raw_oscillators:
            if isinstance(osc, dict):
                phases.append(float(osc.get("phase", 0.0)))
                freqs.append(float(osc.get("frequency", 1.0)))
            else:
                phases.append(0.0)
                freqs.append(1.0)

        # Initial order parameter
        initial_op = self._order_parameter(phases)

        # Simulate Kuramoto dynamics
        final_phases = self._simulate_kuramoto(phases, freqs, K, T, dt)

        # Final order parameter
        final_op = self._order_parameter(final_phases)
        r = final_op["r"]
        synchrony_index = r ** 2

        # Estimate critical coupling K_c
        # For Lorentzian with half-width gamma, K_c = 2*gamma
        freq_mean = sum(freqs) / len(freqs)
        freq_spread = math.sqrt(sum((f - freq_mean) ** 2 for f in freqs) / len(freqs))
        gamma = max(0.001, freq_spread)  # Half-width proxy
        K_c = 2.0 * gamma

        # Coherence time: K/(K-K_c) when K > K_c, else infinity proxy
        if K > K_c:
            coherence_time = K / (K - K_c)
        else:
            coherence_time = float("inf")

        # Dhikr score: normalised order parameter
        dhikr_score = round(r, 4)

        # Normalize final phases to [0, 2*pi]
        two_pi = 2.0 * math.pi
        final_phases_norm = [p % two_pi for p in final_phases]

        return {
            "order_parameter": round(r, 4),
            "synchrony_index": round(synchrony_index, 4),
            "coherence_time": round(coherence_time, 4) if coherence_time != float("inf") else "inf",
            "initial_order_parameter": round(initial_op["r"], 4),
            "final_phases": [round(p, 4) for p in final_phases_norm],
            "mean_phase": round(final_op["psi"], 4),
            "critical_coupling": round(K_c, 4),
            "coupling_strength": K,
            "dhikr_score": dhikr_score,
            "n_oscillators": len(phases),
            "verse_reference": "Quran 13:28 (a-la bi-dhikr Allah tatma'inn al-qulub), 33:41-42",
            "islamic_source": self.islamic_source,
            "framework": self.framework,
        }

    def verify(self) -> Dict[str, Any]:
        """Verify model correctness via internal consistency checks."""
        checks = []

        # Check 1: Zero coupling => order parameter reflects initial spread
        r0 = self.compute({
            "oscillators": [
                {"frequency": 1.0, "phase": 0.0},
                {"frequency": 1.0, "phase": math.pi},
            ],
            "coupling_strength": 0.0,
            "simulation_time": 1.0,
        })
        checks.append({
            "name": "zero_coupling_no_sync",
            "passed": r0["order_parameter"] <= 0.5,
        })

        # Check 2: High coupling => higher synchrony than low coupling
        r_low = self.compute({
            "oscillators": [
                {"frequency": 1.0, "phase": 0.0},
                {"frequency": 1.2, "phase": 0.5},
                {"frequency": 0.8, "phase": 1.5},
            ],
            "coupling_strength": 0.1,
            "simulation_time": 5.0,
        })
        r_high = self.compute({
            "oscillators": [
                {"frequency": 1.0, "phase": 0.0},
                {"frequency": 1.2, "phase": 0.5},
                {"frequency": 0.8, "phase": 1.5},
            ],
            "coupling_strength": 5.0,
            "simulation_time": 5.0,
        })
        checks.append({
            "name": "high_coupling_more_sync",
            "passed": r_high["order_parameter"] >= r_low["order_parameter"],
        })

        # Check 3: Order parameter in [0,1]
        checks.append({
            "name": "order_parameter_in_unit_interval",
            "passed": 0.0 <= r_high["order_parameter"] <= 1.0,
        })

        # Check 4: Synchrony index = order_parameter^2
        r = r_high["order_parameter"]
        expected_si = round(r ** 2, 4)
        checks.append({
            "name": "synchrony_index_equals_r_squared",
            "passed": abs(r_high["synchrony_index"] - expected_si) < 1e-3,
        })

        # Check 5: compute returns all required keys
        result = self.compute({})
        for key in ["order_parameter", "synchrony_index", "coherence_time"]:
            checks.append({
                "name": f"key_{key}_present",
                "passed": key in result,
            })

        all_passed = all(c["passed"] for c in checks)
        return {"valid": all_passed, "checks": checks, "model_id": self.model_id}


if __name__ == "__main__":
    model = DhikrOscilatoryCoherence()
    result = model.compute({
        "oscillators": [
            {"frequency": 1.0, "phase": 0.0},
            {"frequency": 1.1, "phase": 0.3},
            {"frequency": 0.9, "phase": 0.6},
            {"frequency": 1.05, "phase": 0.9},
            {"frequency": 0.95, "phase": 1.2},
        ],
        "coupling_strength": 3.0,
        "simulation_time": 20.0,
    })
    print(f"Order parameter (synchrony): {result['order_parameter']}")
    print(f"Synchrony index: {result['synchrony_index']}")
    print(f"Dhikr score: {result['dhikr_score']}")
    v = model.verify()
    print(f"Verification: {v['valid']}")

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
