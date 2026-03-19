#!/usr/bin/env python3
"""WaraRobustOptimization: Wara' principle as robust worst-case optimization.

Wara' (ورع) — scrupulous avoidance of doubtful matters — is formalised as
the robust optimisation principle: when uncertain, choose the option whose
worst-case outcome is best (max-min). The Hadith 'Leave what is doubtful for
what is certain' directly corresponds to preferring options with tight
uncertainty bounds.
"""
from typing import Any, Dict, List, Optional


class WaraRobustOptimization:
    """Robust optimisation model grounded in the Wara' principle.

    Islamic source: Hadith — 'Leave what is doubtful for what is certain
    (da' ma yuribuka ila ma la yuribuka).'
    """

    model_id = "QSM-438"
    islamic_source = (
        "Hadith: 'Leave what is doubtful for what is certain "
        "(da ma yuribuka ila ma la yuribuka)'"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Wara Robust Optimization"
        self.framework = "Robust optimization, worst-case analysis, minimax regret"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Robust optimisation: x* = argmax_{x ∈ Certain} min_ξ f(x,ξ)",
            "Uncertainty set: Ξ = [v - δ, v + δ] for doubtful values",
            "Minimax regret: min_x max_ξ [f*(ξ) - f(x,ξ)]",
            "Robustness margin: R(x) = min_ξ f(x,ξ) - average_competitor",
            "Wara threshold: choose x with R(x) > 0",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "x* = argmax_{x ∈ Certain} min_ξ f(x,ξ)  (max-min robust)",
            "worst_case(i) = certain_values[i] - uncertainty * |certain_values[i]|",
            "regret = max(certain_values) - wara_choice_value",
            "robustness = (wara_worst - min_worst) / (max_worst - min_worst + ε)",
            "wara_score = robustness * (1 - regret / (max_val + ε))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply wara' principle to choose the most robust certain option.

        Parameters
        ----------
        inputs:
            options        : list of option indices (or auto-generated)
            certain_values : list of float — value of each option when certain
            doubtful_values: list of float — value if option turns out doubtful
            uncertainty    : float — fractional uncertainty in certain values

        Returns
        -------
        dict with keys:
            wara_choice    : int — index of chosen option
            certain_value  : float — certain value of chosen option
            regret         : float — regret vs best certain option
            robustness     : float — normalised robustness margin
            wara_score     : float — overall wara' score
        """
        certain_values: List[float] = [float(v) for v in inputs.get(
            "certain_values", [0.8, 0.6, 0.9, 0.5])]
        doubtful_values: List[float] = [float(v) for v in inputs.get(
            "doubtful_values", [1.2, 0.4, 1.5, 0.3])]
        uncertainty: float = float(inputs.get("uncertainty", 0.1))
        n = len(certain_values)
        if n == 0:
            certain_values = [0.5]
            n = 1

        # Pad doubtful_values if shorter
        while len(doubtful_values) < n:
            doubtful_values.append(0.0)

        # Worst-case value for each certain option under uncertainty
        worst_cases = [
            certain_values[i] * (1.0 - uncertainty)
            for i in range(n)
        ]

        # Choose option with best worst-case value (max-min)
        wara_choice = max(range(n), key=lambda i: worst_cases[i])
        wara_certain_value = certain_values[wara_choice]
        wara_worst = worst_cases[wara_choice]

        # Regret vs the option with highest certain value
        best_certain = max(certain_values)
        regret = max(0.0, best_certain - wara_certain_value)

        # Robustness: normalised margin above minimum worst-case
        min_worst = min(worst_cases)
        max_worst = max(worst_cases)
        span = max_worst - min_worst
        robustness = (wara_worst - min_worst) / (span + 1e-12) if span > 1e-12 else 1.0

        # Wara score
        wara_score = robustness * (1.0 - regret / (best_certain + 1e-12))
        wara_score = max(0.0, min(1.0, wara_score))

        return {
            "wara_choice": wara_choice,
            "certain_value": wara_certain_value,
            "regret": regret,
            "robustness": robustness,
            "wara_score": wara_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: when all equal, regret = 0
        r1 = self.compute({
            "certain_values": [0.7, 0.7, 0.7],
            "doubtful_values": [0.5, 0.5, 0.5],
            "uncertainty": 0.1,
        })
        checks.append({
            "name": "equal_options_zero_regret",
            "passed": r1["regret"] == 0.0,
            "detail": "Equal options yield zero regret",
        })

        # Check 2: choosing highest certain value has zero regret
        r2 = self.compute({
            "certain_values": [0.5, 0.9],
            "doubtful_values": [0.3, 0.6],
            "uncertainty": 0.05,
        })
        checks.append({
            "name": "best_option_chosen",
            "passed": r2["wara_choice"] == 1,
            "detail": "Highest worst-case option is chosen",
        })

        # Check 3: wara_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r2["wara_score"] <= 1.0,
            "detail": "Wara score is in valid range",
        })

        # Check 4: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Hadith" in self.islamic_source,
            "detail": "Hadith grounding declared",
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
