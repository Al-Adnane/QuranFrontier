#!/usr/bin/env python3
"""MalakMawtTransition: Angel of Death as quantum phase transition operator.

Malak al-Mawt (ملك الموت) — mentioned in Al-An'am:61 and As-Sajdah:11.
Modelled as a quantum transition operator taking a state from life to barzakh:
sudden approximation in quantum mechanics, state vector collapse.
"""
from typing import Any, Dict, List, Optional
import math


class MalakMawtTransition:
    """Quantum phase transition model for the transition at death.

    Islamic source: Al-An'am:61; As-Sajdah:11.
    Framework: Quantum sudden approximation, state transition, phase change operator.
    """

    model_id = "QSM-658"
    islamic_source = "Quran Al-An'am:61; As-Sajdah:11"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    H_BAR = 1.054571817e-34  # J·s

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Malak Mawt Transition"
        self.framework = "Quantum sudden approximation, phase transition, state vector evolution"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Time evolution: |psi(t)> = exp(-i*H*t/hbar) |psi(0)>",
            "Sudden approximation: delta_t << hbar/Delta_E",
            "Transition probability: P = |<psi_f|psi_i>|^2",
            "Phase transition order parameter: phi (life) -> 0 (barzakh)",
            "Quantum Zeno: frequent measurement prevents transition",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "|psi(t)> = U(t)|psi(0)>, U = exp(-iHt/hbar)",
            "Sudden: P_{i->f} = |<f|i>|^2",
            "Adiabatic: delta_t >> hbar/Delta_E (state follows)",
            "Quantum Zeno: P_survival(n) = cos^2n(epsilon)",
            "Decoherence time: tau_D = hbar / (k_B * T)",
        ]

    def transition_probability(self, overlap: float) -> float:
        """Transition probability P = |<f|i>|^2 = overlap^2."""
        return max(0.0, min(1.0, overlap)) ** 2

    def decoherence_time(self, temperature_K: float) -> float:
        """tau_D = hbar / (k_B * T) (s)."""
        k_B = 1.380649e-23
        return self.H_BAR / (k_B * max(temperature_K, 1e-10))

    def zeno_survival_probability(self, n_measurements: int,
                                   epsilon_rad: float) -> float:
        """P_survival = cos^(2n)(epsilon) — Quantum Zeno effect."""
        return math.cos(epsilon_rad) ** (2 * n_measurements)

    def sudden_approx_valid(self, delta_t: float, delta_E_J: float) -> bool:
        """True if sudden approximation is valid: delta_t << hbar/Delta_E."""
        return delta_t < self.H_BAR / max(delta_E_J, 1e-50)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute quantum transition parameters.

        Parameters
        ----------
        inputs:
            overlap         : float — state vector overlap <f|i> (default 0.1)
            temperature_K   : float — environment temperature (default 300 K)
            n_zeno          : int   — number of Zeno measurements (default 10)
            epsilon_rad     : float — perturbation angle (default 0.1)

        Returns
        -------
        dict with transition_prob, decoherence_time_s, zeno_survival.
        """
        overlap = float(inputs.get("overlap", 0.1))
        T = float(inputs.get("temperature_K", 300.0))
        n = int(inputs.get("n_zeno", 10))
        eps = float(inputs.get("epsilon_rad", 0.1))

        P = self.transition_probability(overlap)
        tau = self.decoherence_time(T)
        P_zeno = self.zeno_survival_probability(n, eps)

        return {
            "transition_probability": P,
            "decoherence_time_s": tau,
            "zeno_survival_probability": P_zeno,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # P = overlap^2
        P = self.transition_probability(0.5)
        checks.append({
            "name": "transition_prob_squared",
            "passed": abs(P - 0.25) < 1e-10,
            "detail": "Transition probability = |overlap|^2",
        })

        # Small epsilon -> high survival (near-zero perturbation keeps state alive)
        P_small_eps = self.zeno_survival_probability(10, 0.01)
        P_large_eps = self.zeno_survival_probability(10, 1.0)
        checks.append({
            "name": "small_perturbation_high_survival",
            "passed": P_small_eps > P_large_eps,
            "detail": "Small perturbation gives higher Zeno survival probability",
        })

        # Decoherence time positive
        tau = self.decoherence_time(300.0)
        checks.append({
            "name": "decoherence_time_positive",
            "passed": tau > 0,
            "detail": "Decoherence time is positive",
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
