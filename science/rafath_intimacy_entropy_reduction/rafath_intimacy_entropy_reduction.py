#!/usr/bin/env python3
"""RafathIntimacyEntropyReduction: Permissible intimacy as localized entropy-reducing process.

Rafath (permissible intimacy within marriage) is modelled thermodynamically:
legitimate union within the bounds of shariah represents a local entropy-reducing
process in an open social system. The Boltzmann entropy formula captures the
reduction in microstates (disorder) achieved through ordered, lawful bonding.
"""
from typing import Any, Dict, List, Optional
import math


class RafathIntimacyEntropyReduction:
    """Thermodynamic model of rafath as local entropy reduction.

    Islamic source: Quran 2:187 (Al-Baqarah:187).
    """

    model_id = "QSM-537"
    islamic_source = "Quran 2:187 (Al-Baqarah:187) — 'uhilla lakum laylat al-siyam al-rafath'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Rafath Intimacy Entropy Reduction"
        self.framework = (
            "Permissible intimacy as localized entropy-reducing process in open "
            "social system; Boltzmann entropy"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Boltzmann entropy: S = k_B * ln(W)",
            "Entropy change: delta_S = k_B * ln(W_final / W_initial)",
            "Open system: delta_S_local < 0 possible when delta_S_env > 0",
            "Social microstate count: W proportional to degrees of freedom",
            "Order parameter: phi = 1 - W_intimacy/W_isolation in [0,1]",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "delta_S_local = -k_B * ln(W_intimacy / W_isolation) < 0",
            "Total entropy: delta_S_total = delta_S_local + delta_S_env >= 0",
            "Order parameter: phi = 1 - exp(delta_S_local / k_B)",
            "Bonding energy: E_bond = -T * delta_S_local",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute entropy change from intimacy as local ordering process.

        Parameters
        ----------
        inputs:
            W_isolation : float — microstates in isolated state (default 100.0).
            W_intimacy  : float — microstates in intimate union (default 10.0).
            k_B         : float — Boltzmann constant (default 1.0 normalised).
            temperature : float — social temperature T (default 1.0).

        Returns
        -------
        dict with keys:
            entropy_change  : delta_S_local = k_B * ln(W_intimacy/W_isolation).
            entropy_reduced : bool — entropy decreased locally.
            order_parameter : phi = 1 - W_intimacy/W_isolation.
            bonding_energy  : E = -T * delta_S_local.
            microstate_ratio: W_intimacy / W_isolation.
        """
        W_iso = float(inputs.get("W_isolation", 100.0))
        W_int = float(inputs.get("W_intimacy", 10.0))
        k_B = float(inputs.get("k_B", 1.0))
        T = float(inputs.get("temperature", 1.0))

        if W_iso <= 0:
            W_iso = 1.0
        if W_int <= 0:
            W_int = 1.0

        ratio = W_int / W_iso
        entropy_change = k_B * math.log(ratio)
        entropy_reduced = entropy_change < 0
        order_parameter = max(0.0, 1.0 - ratio)
        bonding_energy = -T * entropy_change

        return {
            "entropy_change": entropy_change,
            "entropy_reduced": entropy_reduced,
            "order_parameter": order_parameter,
            "bonding_energy": bonding_energy,
            "microstate_ratio": ratio,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"W_isolation": 100.0, "W_intimacy": 10.0})
        r_eq = self.compute({"W_isolation": 50.0, "W_intimacy": 50.0})

        checks.append({
            "name": "entropy_reduced_when_W_int_less",
            "passed": r["entropy_reduced"] is True,
            "detail": "Fewer microstates => local entropy reduction",
        })
        checks.append({
            "name": "zero_entropy_change_equal_W",
            "passed": abs(r_eq["entropy_change"]) < 1e-9,
            "detail": "Equal microstates => no entropy change",
        })
        checks.append({
            "name": "bonding_energy_positive",
            "passed": r["bonding_energy"] > 0,
            "detail": "Ordering releases energy",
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
