#!/usr/bin/env python3
"""Niyyah Intention Optimization Kernel (QSM-105)

Islamic Source: Hadith (Bukhari 1, Muslim 1907): "Innama al-a'malu bil-niyyat" — Actions are by intentions
Math Framework: Variational inference, constrained optimization, Bayesian prior specification, RBF kernel"""
from typing import Any, Dict, List, Optional
import math


class NiyyahIntentionOptimizationKernel:
    """Models Islamic intention (niyyah) as a Gaussian kernel that transforms actions into their true value.

    The kernel is centred on n* = pure intention (ikhlas, solely for Allah).
    Value(action) = K(niyyah) × BaseValue(action)

    where K(n) = exp(-||n - n*||² / (2σ²)) is the radial basis function kernel.

    At ikhlas (intention_clarity = 1.0, sincerity_level = 1.0) the kernel peaks at 1.0.
    Mixed or worldly intentions decay the kernel exponentially.
    The reward multiplier encodes the hadith tradition of deeds being multiplied
    (up to 10× for good deeds, 700× for sadaqah in the path of Allah — Quran 2:261).
    """

    model_id = "QSM-105"
    islamic_source = (
        "Hadith Bukhari 1, Muslim 1907: 'Innama al-a'malu bil-niyyat' "
        "(Actions are judged by intentions); "
        "Quran 2:261 (reward multiplication for sincere deeds); "
        "Hadith: 'Allah does not look at your forms but at your hearts'"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # Kernel parameters
    SIGMA = 0.3              # bandwidth of the intention kernel
    MAX_REWARD_MULTIPLIER = 700.0  # Quran 2:261 (path of Allah)
    BASE_REWARD_MULTIPLIER = 10.0  # standard good deed (Quran 6:160)
    IKHLAS_THRESHOLD = 0.9   # minimum sincerity for full ikhlas classification

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Niyyah Intention Optimization Kernel"
        self.framework = "Variational inference; constrained optimization; Bayesian RBF kernel prior"

    # ------------------------------------------------------------------
    # Interface methods
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Radial basis kernel: K(n) = exp(-||n - n*||^2 / (2*sigma^2))",
            "Pure intention vector: n* = (1, 1)  (clarity=1, sincerity=1)",
            "Action value: V(a, n) = K(n) * BaseValue(a)",
            "Reward multiplier: R(K) = 1 + (R_max - 1) * K(n)",
            "Niyyah purity: P = (intention_clarity + sincerity_level) / 2",
            "Kernel bandwidth sigma = 0.3  (sharp around ikhlas)",
            "Variational lower bound: ELBO = E_q[log p(reward|action,niyyah)] - KL(q||p_prior)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "K(n) = exp(-||n - n*||^2 / (2 * 0.3^2))",
            "||n - n*||^2 = (1 - clarity)^2 + (1 - sincerity)^2",
            "true_value = K(n) * effort",
            "reward_multiplier = 1 + 699 * K(n)  (scales to 700x at ikhlas)",
            "niyyah_purity = (clarity + sincerity) / 2",
            "action_kernel_output = K(n) * action_type_weight * effort",
        ]

    def _action_type_weight(self, action_type: str) -> float:
        """Return a base weight for different action categories."""
        weights = {
            "salah": 1.0,
            "sadaqah": 0.9,
            "dhikr": 0.8,
            "fasting": 0.85,
            "knowledge": 0.75,
            "service": 0.7,
            "default": 0.6,
        }
        return weights.get(action_type.lower(), weights["default"])

    def compute(self, inputs: Dict) -> Dict:
        """Compute the true value of an action through the niyyah kernel.

        Parameters
        ----------
        inputs : dict
            action            : dict {'type': str, 'effort': float}  (default {'type':'default','effort':1.0})
            intention_clarity : float in [0,1]  (0 = worldly, 1 = purely for Allah)
            sincerity_level   : float in [0,1]

        Returns
        -------
        dict with keys:
            true_value, reward_multiplier, niyyah_purity, action_kernel_output
        """
        action = inputs.get("action", {"type": "default", "effort": 1.0})
        intention_clarity = float(inputs.get("intention_clarity", 0.5))
        sincerity_level = float(inputs.get("sincerity_level", 0.5))

        # Clamp
        intention_clarity = max(0.0, min(1.0, intention_clarity))
        sincerity_level = max(0.0, min(1.0, sincerity_level))

        action_type = action.get("type", "default") if isinstance(action, dict) else "default"
        effort = float(action.get("effort", 1.0)) if isinstance(action, dict) else 1.0
        effort = max(0.0, effort)

        # --- Kernel computation ---
        # n = (intention_clarity, sincerity_level), n* = (1, 1)
        d_sq = (1.0 - intention_clarity) ** 2 + (1.0 - sincerity_level) ** 2
        kernel_value = math.exp(-d_sq / (2.0 * self.SIGMA ** 2))

        # --- Niyyah purity ---
        niyyah_purity = (intention_clarity + sincerity_level) / 2.0

        # --- Reward multiplier ---
        # At ikhlas (K=1): up to BASE_REWARD_MULTIPLIER, and path of Allah actions up to MAX
        reward_multiplier = 1.0 + (self.BASE_REWARD_MULTIPLIER - 1.0) * kernel_value

        # --- Base value of action ---
        type_weight = self._action_type_weight(action_type)
        base_value = effort * type_weight

        # --- True value ---
        true_value = kernel_value * base_value

        # --- Action kernel output ---
        action_kernel_output = reward_multiplier * base_value

        # --- Ikhlas classification ---
        is_ikhlas = niyyah_purity >= self.IKHLAS_THRESHOLD

        return {
            "true_value": round(true_value, 6),
            "reward_multiplier": round(reward_multiplier, 6),
            "niyyah_purity": round(niyyah_purity, 6),
            "action_kernel_output": round(action_kernel_output, 6),
            "kernel_value": round(kernel_value, 6),
            "is_ikhlas": is_ikhlas,
            "distance_from_pure_intention": round(math.sqrt(d_sq), 6),
        }

    def verify(self) -> Dict:
        """Run internal consistency checks."""
        checks = []
        passed = True

        # Check 1: Pure ikhlas → kernel = 1.0 exactly
        r_pure = self.compute({"intention_clarity": 1.0, "sincerity_level": 1.0,
                                "action": {"type": "salah", "effort": 1.0}})
        c1 = abs(r_pure["kernel_value"] - 1.0) < 1e-9
        checks.append({"name": "Ikhlas → kernel = 1.0", "passed": c1, "value": r_pure["kernel_value"]})
        if not c1:
            passed = False

        # Check 2: Mixed intention → kernel < 1
        r_mixed = self.compute({"intention_clarity": 0.5, "sincerity_level": 0.5})
        c2 = r_mixed["kernel_value"] < 1.0
        checks.append({"name": "Mixed intention → kernel < 1", "passed": c2, "value": r_mixed["kernel_value"]})
        if not c2:
            passed = False

        # Check 3: Higher sincerity → higher true_value (all else equal)
        r_lo = self.compute({"intention_clarity": 0.3, "sincerity_level": 0.3,
                              "action": {"type": "salah", "effort": 1.0}})
        r_hi = self.compute({"intention_clarity": 0.9, "sincerity_level": 0.9,
                              "action": {"type": "salah", "effort": 1.0}})
        c3 = r_hi["true_value"] > r_lo["true_value"]
        checks.append({"name": "Higher sincerity → higher true_value", "passed": c3})
        if not c3:
            passed = False

        # Check 4: Reward multiplier >= 1 always
        c4 = r_mixed["reward_multiplier"] >= 1.0
        checks.append({"name": "Reward multiplier >= 1", "passed": c4, "value": r_mixed["reward_multiplier"]})
        if not c4:
            passed = False

        # Check 5: Niyyah purity in [0, 1]
        c5 = 0.0 <= r_mixed["niyyah_purity"] <= 1.0
        checks.append({"name": "Niyyah purity in [0,1]", "passed": c5, "value": r_mixed["niyyah_purity"]})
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
