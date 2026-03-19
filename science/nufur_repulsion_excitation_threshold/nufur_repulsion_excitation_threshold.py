#!/usr/bin/env python3
"""NufurRepulsionExcitationThreshold: Spiritual repulsion from sin as neural excitation threshold.

Nufur (aversion/repulsion from sin) is modelled neuroscientifically as the
threshold-crossing event in amygdala-prefrontal circuits. When moral membrane
potential V_m exceeds theta_repel, the circuit fires — generating the aversive
repulsion response that steers behaviour away from sin.
"""
from typing import Any, Dict, List, Optional
import math


class NufurRepulsionExcitationThreshold:
    """Neural threshold model of nufur (spiritual repulsion from sin).

    Islamic sources: Quran 2:206 (Al-Baqarah:206); 17:41 (Al-Isra:41).
    """

    model_id = "QSM-541"
    islamic_source = "Quran 2:206 (Al-Baqarah:206); 17:41 (Al-Isra:41)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nufur Repulsion Excitation Threshold"
        self.framework = (
            "Spiritual repulsion from sin as neural excitation threshold in "
            "amygdala-prefrontal circuit; exponential firing rate"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Threshold condition: V_m >= theta_repel => circuit fires",
            "Firing rate: f = A * exp(-(V_m - theta) / tau)",
            "Leaky integrate-and-fire: dV/dt = -(V - V_rest)/tau_m + I_sin/C",
            "Refractory period: circuit silent for t_ref after firing",
            "Amygdala-prefrontal coupling: J_AP * x_amyg + J_PA * x_pfc",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "V_m >= theta_repel => firing_rate = A * exp(-(V_m - theta)/tau)",
            "Repulsion strength: R = firing_rate / A_max in [0,1]",
            "Threshold gap: delta_V = V_m - theta_repel",
            "Sub-threshold: firing_rate = 0 when V_m < theta_repel",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute neural firing rate and repulsion strength.

        Parameters
        ----------
        inputs:
            V_m          : float — membrane potential (default 0.6).
            theta_repel  : float — repulsion threshold (default 0.5).
            A            : float — max firing amplitude (default 1.0).
            tau          : float — time constant (default 0.1).

        Returns
        -------
        dict with keys:
            firing_rate      : f = A * exp(-(V_m - theta)/tau) if V_m >= theta.
            threshold_crossed: bool — V_m >= theta_repel.
            repulsion_strength: normalised repulsion in [0,1].
            threshold_gap    : V_m - theta_repel.
        """
        V_m = float(inputs.get("V_m", 0.6))
        theta = float(inputs.get("theta_repel", 0.5))
        A = float(inputs.get("A", 1.0))
        tau = float(inputs.get("tau", 0.1))

        if tau <= 0:
            tau = 0.01
        if A <= 0:
            A = 1.0

        threshold_crossed = V_m >= theta
        delta_V = V_m - theta

        if threshold_crossed:
            # Firing rate: A * exp(-(V_m - theta)/tau)
            # At threshold (delta_V=0): rate = A (maximum)
            # Above threshold: rate decreases exponentially
            firing_rate = A * math.exp(-delta_V / tau)
        else:
            firing_rate = 0.0

        repulsion_strength = min(1.0, firing_rate / A) if A > 0 else 0.0

        return {
            "firing_rate": firing_rate,
            "threshold_crossed": threshold_crossed,
            "repulsion_strength": repulsion_strength,
            "threshold_gap": delta_V,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_sub = self.compute({"V_m": 0.3, "theta_repel": 0.5})
        r_at = self.compute({"V_m": 0.5, "theta_repel": 0.5, "A": 1.0})

        checks.append({
            "name": "sub_threshold_no_firing",
            "passed": r_sub["firing_rate"] == 0.0 and not r_sub["threshold_crossed"],
            "detail": "Below threshold: no firing",
        })
        checks.append({
            "name": "at_threshold_fires",
            "passed": r_at["threshold_crossed"] and r_at["firing_rate"] > 0,
            "detail": "At threshold: circuit fires",
        })
        checks.append({
            "name": "repulsion_in_range",
            "passed": 0.0 <= r_at["repulsion_strength"] <= 1.0,
            "detail": "Repulsion strength is in [0,1]",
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
