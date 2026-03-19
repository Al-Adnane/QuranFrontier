#!/usr/bin/env python3
"""IbrahimSequentialTrials: Sequential trials with optional stopping.

Quran 2:124 — "When his Lord tested Ibrahim with commands and he fulfilled
them all." This models the sequential passing of trials as a product of
independent Bernoulli events. The Ibrahim score rewards completing all trials.
"""
import math
import random
from typing import Any, Dict, List, Optional


class IbrahimSequentialTrials:
    """Sequential Bayesian decision theory grounded in Quran 2:124.

    Islamic source: Quran 2:124 — "When his Lord tested Ibrahim with commands
    and he fulfilled them all."
    """

    model_id = "QSM-416"
    islamic_source = "Quran 2:124 — 'When his Lord tested Ibrahim with commands and he fulfilled them all'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ibrahim Sequential Trials"
        self.framework = "Sequential Bayesian decision theory, optional stopping"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Sequential Bernoulli trials: X_i ~ Bernoulli(p_i)",
            "Joint success probability: P(all pass) = prod(p_i)",
            "Expected trials until first failure: E[T] = sum 1/(1-p_i) for p_i < 1",
            "Ibrahim score: tanh(P_all_pass * n_trials)",
            "Optional stopping: stop at first failure",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(all pass) = prod_{i=1}^{n} p_i",
            "E[trials until failure] = sum_{i} 1/(1-p_i)  (for p_i < 1)",
            "ibrahim_score = tanh(probability_all_pass * n_trials)",
            "expected_trials = sum 1/(1-p_i)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run sequential trials and compute Ibrahim metrics.

        Parameters
        ----------
        inputs:
            n_trials        : int   — number of trials.
            trial_difficulty: List[float] — difficulty per trial in [0,1] (unused in score).
            success_probs   : List[float] — success probability per trial.
            seed            : int   — RNG seed.

        Returns
        -------
        dict with keys:
            trials_passed       : int   — number of trials passed before stopping.
            probability_all_pass: float — P(all pass) = product of success_probs.
            expected_trials     : float — expected trials until first failure.
            ibrahim_score       : float — tanh-normalised completion score.
        """
        n_trials: int = int(inputs.get("n_trials", 5))
        success_probs: List[float] = inputs.get("success_probs", [0.9] * n_trials)
        seed: int = int(inputs.get("seed", 42))

        # Ensure we have exactly n_trials probabilities
        if len(success_probs) < n_trials:
            success_probs = list(success_probs) + [0.9] * (n_trials - len(success_probs))
        success_probs = [max(0.0, min(1.0, float(p))) for p in success_probs[:n_trials]]

        rng = random.Random(seed)

        # Simulate sequential trials; stop at first failure
        trials_passed = 0
        for p in success_probs:
            if rng.random() < p:
                trials_passed += 1
            else:
                break

        # Analytical probability of passing all trials
        prob_all_pass = 1.0
        for p in success_probs:
            prob_all_pass *= p

        # Expected number of trials until first failure
        # E[T] = sum 1/(1-p_i) only valid for p_i < 1; cap at large value for p_i=1
        expected_trials = 0.0
        for p in success_probs:
            if p < 1.0:
                expected_trials += 1.0 / (1.0 - p)
            else:
                expected_trials += 1e6  # essentially infinite patience

        ibrahim_score = math.tanh(prob_all_pass * n_trials)

        return {
            "trials_passed": trials_passed,
            "probability_all_pass": prob_all_pass,
            "expected_trials": expected_trials,
            "ibrahim_score": ibrahim_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: deterministic success probs of 1.0 always passes all
        r1 = self.compute({"n_trials": 5, "success_probs": [1.0] * 5, "seed": 0})
        checks.append({
            "name": "certain_success",
            "passed": r1["trials_passed"] == 5 and abs(r1["probability_all_pass"] - 1.0) < 1e-9,
            "detail": "All p=1.0 means all trials are always passed",
        })

        # Check 2: probability_all_pass = product of individual probs
        probs = [0.8, 0.7, 0.9]
        r2 = self.compute({"n_trials": 3, "success_probs": probs, "seed": 99})
        expected_prod = 0.8 * 0.7 * 0.9
        checks.append({
            "name": "product_rule",
            "passed": abs(r2["probability_all_pass"] - expected_prod) < 1e-9,
            "detail": "P(all pass) equals product of individual probabilities",
        })

        # Check 3: ibrahim_score in (0, 1)
        checks.append({
            "name": "ibrahim_score_range",
            "passed": 0.0 < r2["ibrahim_score"] < 1.0,
            "detail": "Ibrahim score is in (0, 1)",
        })

        # Check 4: islamic source present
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
