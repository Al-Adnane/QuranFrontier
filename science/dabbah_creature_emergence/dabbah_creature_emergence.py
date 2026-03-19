#!/usr/bin/env python3
"""DabbahCreatureEmergence: Dabbah (creature) as complexity threshold emergence.

Dabbah (دابة) — creature mentioned in An-Naml:82 and Hud:6. Modelled as a
complexity threshold model: Shannon entropy measures system complexity, and
emergence occurs when complexity exceeds a critical threshold.
"""
from typing import Any, Dict, List, Optional
import math


class DabbahCreatureEmergence:
    """Complexity threshold model for emergent creature behaviour.

    Islamic source: An-Naml:82; Hud:6.
    Framework: Shannon entropy complexity, emergence threshold, critical point.
    """

    model_id = "QSM-638"
    islamic_source = "Quran An-Naml:82; Hud:6"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Dabbah Creature Emergence"
        self.framework = "Complexity threshold, Shannon entropy, emergence, critical phenomena"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Shannon entropy: H = -sum_i p_i * log2(p_i)",
            "Emergence condition: C(t) > C_threshold",
            "Complexity: C = H_interaction - H_components",
            "Logical depth ~ time to compute from minimum description",
            "Phase transition at C = C_critical",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H = -sum_i p_i * log2(p_i)",
            "C(t) > C_threshold => emergence",
            "C = H_system - sum_i H_i  (integration)",
            "dC/dt > 0  during growth phase",
            "Emergence: discrete jump at critical threshold",
        ]

    def shannon_entropy(self, probabilities: List[float]) -> float:
        """H = -sum p_i * log2(p_i) bits."""
        H = 0.0
        for p in probabilities:
            if p > 0:
                H -= p * math.log2(p)
        return H

    def complexity_measure(self, system_probs: List[float],
                           component_probs_list: List[List[float]]) -> float:
        """Integrated information: C = H_system - sum H_components."""
        H_sys = self.shannon_entropy(system_probs)
        H_parts = sum(self.shannon_entropy(cp) for cp in component_probs_list)
        return H_sys - H_parts

    def has_emerged(self, complexity: float, threshold: float = 2.0) -> bool:
        """Returns True if complexity exceeds emergence threshold."""
        return complexity > threshold

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute emergence based on system complexity.

        Parameters
        ----------
        inputs:
            system_probs     : List[float] — system state distribution
            component_probs  : List[List[float]] — component distributions
            threshold        : float — emergence threshold in bits (default 2.0)

        Returns
        -------
        dict with system_entropy, complexity, has_emerged, threshold.
        """
        sys_probs = inputs.get("system_probs", [0.25, 0.25, 0.25, 0.25])
        comp_probs = inputs.get("component_probs", [[0.5, 0.5], [0.5, 0.5]])
        threshold = float(inputs.get("threshold", 2.0))

        H_sys = self.shannon_entropy(sys_probs)
        C = self.complexity_measure(sys_probs, comp_probs)
        emerged = self.has_emerged(C, threshold)

        return {
            "system_entropy": H_sys,
            "complexity": C,
            "has_emerged": emerged,
            "threshold": threshold,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Uniform distribution maximises entropy
        H_uniform = self.shannon_entropy([0.25, 0.25, 0.25, 0.25])
        H_peaked = self.shannon_entropy([0.97, 0.01, 0.01, 0.01])
        checks.append({
            "name": "uniform_max_entropy",
            "passed": H_uniform > H_peaked,
            "detail": "Uniform distribution has higher entropy than peaked",
        })

        # Entropy non-negative
        H = self.shannon_entropy([0.5, 0.5])
        checks.append({
            "name": "entropy_non_negative",
            "passed": H >= 0,
            "detail": "Shannon entropy is non-negative",
        })

        # Single state has zero entropy
        H_zero = self.shannon_entropy([1.0])
        checks.append({
            "name": "certain_state_zero_entropy",
            "passed": abs(H_zero) < 1e-10,
            "detail": "Deterministic state has zero entropy",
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
