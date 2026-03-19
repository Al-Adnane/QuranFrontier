#!/usr/bin/env python3
"""SakinahTranquilityCoherence: Divine tranquility as quantum coherence state.

Sakinah (Divine tranquility/peace) is modelled as a maximally coherent quantum
state in consciousness field theory. Coherence is measured as the sum of
off-diagonal density matrix elements; sakinah corresponds to pure state with
maximum coherence, while decoherence models spiritual disturbance.
"""
from typing import Any, Dict, List, Optional
import math


class SakinahTranquilityCoherence:
    """Quantum coherence model of sakinah (Divine tranquility).

    Islamic sources: Quran 2:248 (Al-Baqarah:248); 9:26 (At-Tawbah:26).
    """

    model_id = "QSM-544"
    islamic_source = "Quran 2:248 (Al-Baqarah:248); 9:26 (At-Tawbah:26)"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sakinah Tranquility Coherence"
        self.framework = (
            "Divine tranquility (sakinah) as quantum coherence state in "
            "consciousness field; rho_sakinah = |psi><psi|"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Density matrix: rho = |psi><psi| (pure state)",
            "Coherence measure: C = sum_{i!=j} |rho_ij|",
            "Decoherence: rho(t) = rho_0 * exp(-Gamma*t) + rho_diag*(1 - exp(-Gamma*t))",
            "Von Neumann entropy: S = -Tr(rho * log(rho)) = 0 for pure state",
            "Bloch vector: r = (Tr(rho*sigma_x), Tr(rho*sigma_y), Tr(rho*sigma_z))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "rho_sakinah = |psi><psi|; coherence C = sum_{i!=j}|rho_ij|",
            "Decoherence rate: dC/dt = -Gamma * C",
            "C(t) = C_0 * exp(-Gamma * t)",
            "Maximum coherence: C_max = (d^2 - d) / d^2 for d-dimensional system",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute coherence for a qubit density matrix under decoherence.

        Parameters
        ----------
        inputs:
            rho_11  : float — diagonal element rho_00 (default 0.5).
            rho_12  : float — off-diagonal |rho_01| (default 0.5).
            gamma   : float — decoherence rate (default 0.1).
            time    : float — elapsed time (default 1.0).

        Returns
        -------
        dict with keys:
            coherence_initial  : C_0 = 2*|rho_12| (off-diagonal sum).
            coherence_at_t     : C(t) = C_0 * exp(-gamma*t).
            is_pure_state      : bool — rho_11*(1-rho_11) = rho_12^2.
            von_neumann_entropy: S = -p*log(p) - (1-p)*log(1-p).
            sakinah_index      : coherence_at_t / coherence_initial.
        """
        rho_11 = float(inputs.get("rho_11", 0.5))
        rho_12 = abs(float(inputs.get("rho_12", 0.5)))
        gamma = float(inputs.get("gamma", 0.1))
        t = float(inputs.get("time", 1.0))

        rho_11 = max(0.0, min(1.0, rho_11))
        rho_22 = 1.0 - rho_11

        # Coherence: sum of off-diagonal absolute values
        coherence_initial = 2.0 * rho_12

        # Decoherence decay
        coherence_at_t = coherence_initial * math.exp(-gamma * t)

        # Pure state condition: det(rho) = 0 => rho_11*rho_22 = rho_12^2
        is_pure_state = abs(rho_11 * rho_22 - rho_12 ** 2) < 1e-6

        # Von Neumann entropy for diagonal (mixed) part
        def safe_log(p: float) -> float:
            return math.log(p) if p > 1e-12 else 0.0

        von_neumann_entropy = -(
            rho_11 * safe_log(rho_11) + rho_22 * safe_log(rho_22)
        ) if rho_11 > 0 and rho_22 > 0 else 0.0

        sakinah_index = coherence_at_t / coherence_initial if coherence_initial > 0 else 1.0

        return {
            "coherence_initial": coherence_initial,
            "coherence_at_t": coherence_at_t,
            "is_pure_state": is_pure_state,
            "von_neumann_entropy": von_neumann_entropy,
            "sakinah_index": sakinah_index,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_pure = self.compute({"rho_11": 0.5, "rho_12": 0.5, "gamma": 0.0, "time": 5.0})
        r_decay = self.compute({"rho_11": 0.5, "rho_12": 0.5, "gamma": 1.0, "time": 5.0})

        checks.append({
            "name": "no_decoherence_preserves_coherence",
            "passed": abs(r_pure["coherence_at_t"] - r_pure["coherence_initial"]) < 1e-9,
            "detail": "Zero gamma preserves coherence",
        })
        checks.append({
            "name": "decoherence_reduces_coherence",
            "passed": r_decay["coherence_at_t"] < r_decay["coherence_initial"],
            "detail": "Positive gamma reduces coherence over time",
        })
        checks.append({
            "name": "sakinah_index_range",
            "passed": 0.0 <= r_decay["sakinah_index"] <= 1.0,
            "detail": "Sakinah index is in [0,1]",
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
