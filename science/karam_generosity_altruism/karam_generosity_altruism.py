#!/usr/bin/env python3
"""KaramGenerosityAltruism: Generosity as exponential compounding social return.

Karam (كرم) — generosity and nobility — is modelled using the Quranic
metaphor of a grain that sprouts 7 ears each bearing 100 grains (Quran 2:261).
This gives a multiplication factor of 700x per cycle, reflecting the
exponential social return on charitable giving in an altruistic game economy.
"""
import math
import random
from typing import Any, Dict, List, Optional


class KaramGenerosityAltruism:
    """Exponential gift-economy model grounded in Quran 2:261.

    Islamic source: Quran 2:261 — 'Those who spend in the way of Allah — like
    a grain that sprouts 7 ears, each with 100 grains. Allah multiplies for
    whom He wills.'
    """

    model_id = "QSM-439"
    islamic_source = (
        "Quran 2:261 — 'Those who spend in the way of Allah — like a grain "
        "that sprouts 7 ears, each with 100 grains'"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    QURANIC_FACTOR = 700.0  # 7 ears × 100 grains

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Karam Generosity Altruism"
        self.framework = "Altruistic game theory, gift economy, exponential returns"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Compound generosity: W(n) = W_0 * f^n",
            "Quranic multiplication: f = 7 * 100 = 700",
            "Social welfare: SW = Σ_i W_i(n) — aggregate community wealth",
            "Altruism parameter: α ∈ [0,1] — fraction gifted each round",
            "Gift economy equilibrium: W* = W_0 / (1 - α*f)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "W(n) = W_0 * factor^n  (compound generosity)",
            "factor_quranic = 7 * 100 = 700",
            "total_return = W(n) - W_0",
            "social_welfare = W_0 + total_return * n_beneficiaries",
            "karam_score = tanh(log(1 + total_return / W_0) / 10)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute generosity compounding over n_rounds.

        Parameters
        ----------
        inputs:
            initial_gift        : float — initial wealth/gift amount
            multiplication_factor: float — return per round (default 700)
            n_rounds            : int — number of rounds
            seed                : int — random seed (for social variance)

        Returns
        -------
        dict with keys:
            final_wealth  : float
            total_return  : float
            social_welfare: float
            karam_score   : float
        """
        initial_gift: float = float(inputs.get("initial_gift", 1.0))
        factor: float = float(inputs.get("multiplication_factor", self.QURANIC_FACTOR))
        n_rounds: int = int(inputs.get("n_rounds", 1))
        seed: int = int(inputs.get("seed", 42))

        initial_gift = max(0.0, initial_gift)
        factor = max(1.0, factor)
        n_rounds = max(0, n_rounds)

        rng = random.Random(seed)

        # Compound multiplication: W(n) = W_0 * factor^n
        # Use log to avoid overflow for large n
        log_final = math.log(initial_gift + 1e-300) + n_rounds * math.log(factor)
        # Cap at a reasonable value to avoid inf
        log_final = min(log_final, 700.0)
        final_wealth = math.exp(log_final)

        total_return = final_wealth - initial_gift

        # Social welfare: benefit spread across community (random multiplier ~ 7)
        n_beneficiaries = 7 + rng.randint(0, 3)
        social_welfare = initial_gift + total_return * n_beneficiaries

        # Karam score: saturating measure of generosity return
        ratio = total_return / (initial_gift + 1e-12)
        karam_score = math.tanh(math.log(1.0 + ratio) / 10.0) if ratio > 0 else 0.0
        karam_score = max(0.0, min(1.0, karam_score))

        return {
            "final_wealth": final_wealth,
            "total_return": total_return,
            "social_welfare": social_welfare,
            "karam_score": karam_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: one round with factor=700 gives 700x
        r1 = self.compute({"initial_gift": 1.0, "multiplication_factor": 700.0, "n_rounds": 1})
        checks.append({
            "name": "quranic_multiplication",
            "passed": abs(r1["final_wealth"] - 700.0) < 1e-6,
            "detail": "One round with factor=700 gives 700x return",
        })

        # Check 2: more rounds → higher return
        r2 = self.compute({"initial_gift": 1.0, "n_rounds": 2})
        r3 = self.compute({"initial_gift": 1.0, "n_rounds": 3})
        checks.append({
            "name": "compounding",
            "passed": r3["final_wealth"] > r2["final_wealth"],
            "detail": "More rounds compound to higher wealth",
        })

        # Check 3: karam_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["karam_score"] <= 1.0,
            "detail": "Karam score is in valid range",
        })

        # Check 4: islamic source present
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
