#!/usr/bin/env python3
"""TadbeerHierarchicalControl: Divine management as hierarchical control system.

Tadbeer (تدبير) means planning, management, or administration. As-Sajdah:5 and
Al-Imran:83 describe Allah managing/administering affairs from heaven to earth.
This model formalises tadbeer as a hierarchical proportional control system where
each level computes u_i = K_i * (r - y_i), aggregated into a control vector U.
H-infinity control minimises the worst-case error norm.
"""
from typing import Any, Dict, List, Optional
import math


class TadbeerHierarchicalControl:
    """Hierarchical control system model of divine administration.

    Islamic source: Quran As-Sajdah:5; Al-Imran:83
    ('yudabbiru al-amra mina al-sama' ila al-ard').
    """

    model_id = "QSM-574"
    islamic_source = "Quran As-Sajdah:5; Al-Imran:83 ('yudabbiru al-amra mina al-sama ila al-ard')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tadbeer Hierarchical Control"
        self.framework = "Hierarchical proportional control, H-infinity optimisation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Level control: u_i = K_i * (r - y_i)",
            "Control vector: U = [u_1, u_2, ..., u_n]",
            "H-infinity norm: ||T||_inf = sup_omega sigma_max(T(jw))",
            "Worst-case error: e_worst = max_i |r - y_i|",
            "Hierarchical gain: K_total = product_i K_i",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "u_i = K_i * (r - y_i)",
            "U = [u_1, ..., u_n]",
            "||U|| = sqrt(sum_i u_i^2)",
            "e_worst = max |r - y_i|",
            "H_inf: minimize sup_w ||T_zw(jw)||",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute hierarchical control signals.

        Parameters
        ----------
        inputs:
            reference     : float      — desired setpoint r (default 1.0).
            outputs       : list[float] — current system outputs y_i (default [0.5, 0.3, 0.7]).
            gains         : list[float] — control gains K_i (default [1.0, 1.0, 1.0]).

        Returns
        -------
        dict with keys:
            control_signals : list of u_i values.
            control_norm    : Euclidean norm of U.
            worst_case_error: max |r - y_i|.
            errors          : list of (r - y_i).
            hierarchical_gain: product of gains.
        """
        r: float = float(inputs.get("reference", 1.0))
        outputs: List[float] = inputs.get("outputs", [0.5, 0.3, 0.7])
        gains: List[float] = inputs.get("gains", [1.0] * len(outputs))

        n = len(outputs)
        if len(gains) < n:
            gains = gains + [1.0] * (n - len(gains))

        errors = [r - float(y) for y in outputs]
        control_signals = [float(gains[i]) * errors[i] for i in range(n)]
        control_norm = math.sqrt(sum(u ** 2 for u in control_signals))
        worst_case_error = max(abs(e) for e in errors) if errors else 0.0
        hierarchical_gain = 1.0
        for g in gains[:n]:
            hierarchical_gain *= float(g)

        return {
            "control_signals": control_signals,
            "control_norm": control_norm,
            "worst_case_error": worst_case_error,
            "errors": errors,
            "hierarchical_gain": hierarchical_gain,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"reference": 1.0, "outputs": [0.0, 0.0, 0.0], "gains": [2.0, 2.0, 2.0]})
        checks.append({
            "name": "control_signals_nonzero",
            "passed": r["control_norm"] > 0,
            "detail": "Control signals are non-zero when error is non-zero",
        })
        checks.append({
            "name": "worst_case_error_positive",
            "passed": r["worst_case_error"] > 0,
            "detail": "Worst-case error is positive when outputs differ from reference",
        })
        # Perfect tracking: outputs = reference → zero control
        r2 = self.compute({"reference": 1.0, "outputs": [1.0, 1.0], "gains": [1.0, 1.0]})
        checks.append({
            "name": "zero_error_zero_control",
            "passed": r2["control_norm"] < 1e-12,
            "detail": "Perfect tracking yields zero control signal",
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
