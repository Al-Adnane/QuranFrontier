#!/usr/bin/env python3
"""Dua Supplication Stochastic Control (QSM-106)

Islamic Source: Quran 40:60 ("ud'uni astajib lakum" — call on Me, I will answer); 2:186 (Allah is near, responds to the caller)
Math Framework: Stochastic control, Markov decision processes, belief-state planning, Bellman optimality"""
from typing import Any, Dict, List, Optional
import math


class DuaSupplicationStochasticControl:
    """Models du'a (supplication) as a stochastic optimal control problem.

    State: (need_urgency, sincerity, persistence, tawakkul)
    Action: whether to continue supplicating (Bellman policy)
    Reward: response_probability × urgency_weight

    The divine promise in Quran 40:60 is encoded as a guaranteed non-zero
    response probability for any sincere supplication (P_min > 0).

    The Bellman equation for the optimal persistence policy:
        V*(s) = max_a [ R(s,a) + gamma * sum_{s'} P(s'|s,a) * V*(s') ]

    is approximated analytically, yielding an optimal number of supplications
    that balances persistence against tawakkul (trust in Allah's wisdom).
    """

    model_id = "QSM-106"
    islamic_source = (
        "Quran 40:60 ('ud'uni astajib lakum' — Call on Me, I will answer you); "
        "Quran 2:186 (Allah is near and responds to the supplicant's call); "
        "Hadith: 'Du'a is the essence of worship' (Tirmidhi)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # MDP parameters
    GAMMA = 0.95              # discount factor (patience in seeking response)
    P_MIN = 0.05              # guaranteed minimum response probability (Quran 40:60 promise)
    TAWAKKUL_AMPLIFIER_MAX = 3.0   # maximum tawakkul amplification factor
    PERSISTENCE_EXPONENT = 0.5     # sub-linear returns on persistence (diminishing marginal effort)
    BASE_RESPONSE_TIME = 1.0       # normalised time unit

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Dua Supplication Stochastic Control"
        self.framework = "Stochastic optimal control; Markov decision processes; Bellman equation; belief-state planning"

    # ------------------------------------------------------------------
    # Interface methods
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "State space: S = (need_urgency u, sincerity s, persistence n, tawakkul tau)",
            "Transition: P(response | dua) proportional to s * n^0.5 * tau",
            "Reward: R(s,a) = response_probability * need_urgency",
            "Bellman equation: V*(s) = max_a [R(s,a) + gamma * sum_{s'} P(s'|s,a) * V*(s')]",
            "Tawakkul amplifier: T(tau) = 1 + (T_max - 1) * tau  in [1, T_max]",
            "Optimal persistence: n* = argmax_n [R(n) - cost(n)]",
            "Expected response time: E[T] = 1 / P(response | dua)",
            "Dua strength: D = sincerity * tawakkul * sqrt(persistence)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(response | dua) = clip(P_min + (1-P_min) * sin * n^0.5 * tau / Z, 0, 1)",
            "tawakkul_amplifier = 1 + 2 * tawakkul",
            "dua_strength = sincerity * tawakkul_amplifier * sqrt(persistence)",
            "optimal_persistence = ceil((1 - sincerity * tawakkul) / (2 * sincerity * tawakkul + 1e-9))",
            "E[response_time] = BASE_TIME / P(response)",
            "V*(s) approx R(s) / (1 - gamma * (1 - P(response)))",
        ]

    def _response_probability(self, sincerity: float, persistence: int, tawakkul: float) -> float:
        """Compute P(divine response | du'a parameters)."""
        # Base probability from sincerity and persistence (sub-linear in persistence)
        base = sincerity * math.sqrt(max(1, persistence)) * tawakkul
        # Normalise: Z chosen so that base=1 → P = 1 - P_min + P_min = 1
        # Z = 1.0 gives sensible scaling; clamp to [P_MIN, 1]
        raw = self.P_MIN + (1.0 - self.P_MIN) * math.tanh(base)
        return max(self.P_MIN, min(1.0, raw))

    def compute(self, inputs: Dict) -> Dict:
        """Compute optimal stochastic control metrics for du'a.

        Parameters
        ----------
        inputs : dict
            need_urgency : float in [0,1]  (default 0.5)
            sincerity    : float in [0,1]  (default 0.7)
            persistence  : int   — number of times supplicating (default 1)
            tawakkul     : float in [0,1]  (default 0.8)

        Returns
        -------
        dict with keys:
            response_probability, expected_response_time, optimal_persistence,
            dua_strength, tawakkul_amplifier
        """
        need_urgency = float(inputs.get("need_urgency", 0.5))
        sincerity = float(inputs.get("sincerity", 0.7))
        persistence = int(inputs.get("persistence", 1))
        tawakkul = float(inputs.get("tawakkul", 0.8))

        # Clamp
        need_urgency = max(0.0, min(1.0, need_urgency))
        sincerity = max(0.0, min(1.0, sincerity))
        tawakkul = max(0.0, min(1.0, tawakkul))
        persistence = max(1, persistence)

        # --- Tawakkul amplifier ---
        tawakkul_amplifier = 1.0 + (self.TAWAKKUL_AMPLIFIER_MAX - 1.0) * tawakkul

        # --- Response probability ---
        response_probability = self._response_probability(sincerity, persistence, tawakkul)

        # --- Expected response time ---
        expected_response_time = self.BASE_RESPONSE_TIME / response_probability

        # --- Dua strength (composite measure) ---
        dua_strength = sincerity * tawakkul_amplifier * math.sqrt(persistence)
        dua_strength = min(dua_strength, 10.0)  # cap for interpretability

        # --- Optimal persistence (Bellman policy) ---
        # Marginal gain of one more persistence: dP/dn decreases as n grows
        # Optimal n* where marginal gain = marginal cost
        # d/dn [P(n)] = (1 - P_min) * (1 - tanh^2(sincerity * sqrt(n) * tawakkul))
        #               * sincerity * tawakkul / (2*sqrt(n))
        # Set equal to cost (normalised = 0.05 per persistence)
        cost_per_persistence = 0.05
        # Analytical approximation for optimal n*
        # tanh(x) ≈ 1 for large x → gain saturates; n* ≈ (sincerity * tawakkul / cost_norm)^2
        norm_gain = sincerity * tawakkul * (1.0 - self.P_MIN)
        if cost_per_persistence > 0 and norm_gain > 0:
            optimal_persistence = max(1, int(math.ceil((norm_gain / (2.0 * cost_per_persistence)) ** 2)))
            optimal_persistence = min(optimal_persistence, 1000)  # sensible upper bound
        else:
            optimal_persistence = 1

        return {
            "response_probability": round(response_probability, 6),
            "expected_response_time": round(expected_response_time, 6),
            "optimal_persistence": optimal_persistence,
            "dua_strength": round(dua_strength, 6),
            "tawakkul_amplifier": round(tawakkul_amplifier, 6),
            "need_urgency": need_urgency,
            "bellman_value": round(response_probability * need_urgency / max(1.0 - self.GAMMA * (1.0 - response_probability), 1e-9), 6),
        }

    def verify(self) -> Dict:
        """Run internal consistency checks."""
        checks = []
        passed = True

        # Check 1: P(response) >= P_MIN (Quran 40:60 guarantee)
        r = self.compute({})
        c1 = r["response_probability"] >= self.P_MIN
        checks.append({"name": "P(response) >= P_MIN (divine promise)", "passed": c1, "value": r["response_probability"]})
        if not c1:
            passed = False

        # Check 2: Higher sincerity → higher response probability
        r_lo = self.compute({"sincerity": 0.1, "tawakkul": 0.5, "persistence": 3})
        r_hi = self.compute({"sincerity": 0.9, "tawakkul": 0.5, "persistence": 3})
        c2 = r_hi["response_probability"] > r_lo["response_probability"]
        checks.append({"name": "Higher sincerity → higher P(response)", "passed": c2})
        if not c2:
            passed = False

        # Check 3: More persistence → higher dua_strength
        r1 = self.compute({"persistence": 1, "sincerity": 0.7, "tawakkul": 0.7})
        r2 = self.compute({"persistence": 10, "sincerity": 0.7, "tawakkul": 0.7})
        c3 = r2["dua_strength"] > r1["dua_strength"]
        checks.append({"name": "More persistence → higher dua_strength", "passed": c3})
        if not c3:
            passed = False

        # Check 4: Tawakkul amplifier in [1, TAWAKKUL_AMPLIFIER_MAX]
        c4 = 1.0 <= r["tawakkul_amplifier"] <= self.TAWAKKUL_AMPLIFIER_MAX + 0.001
        checks.append({"name": f"Tawakkul amplifier in [1, {self.TAWAKKUL_AMPLIFIER_MAX}]", "passed": c4, "value": r["tawakkul_amplifier"]})
        if not c4:
            passed = False

        # Check 5: Expected response time > 0
        c5 = r["expected_response_time"] > 0.0
        checks.append({"name": "Expected response time > 0", "passed": c5, "value": r["expected_response_time"]})
        if not c5:
            passed = False

        return {"valid": passed, "checks": checks, "model_id": self.model_id}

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
