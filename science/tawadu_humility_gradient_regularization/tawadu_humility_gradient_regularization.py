#!/usr/bin/env python3
"""Tawadu Humility Gradient Regularization (QSM-118)
Islamic Source: Quran 25:63 (servants of Rahman walk humbly on earth); 17:37 (do not walk with arrogance)
Math Framework: Gradient descent with L2 regularization, Riemannian manifold learning, Fisher information
"""
from typing import Any, Dict, List, Optional
import math


class TawaduHumilityGradientRegularization:
    model_id = "QSM-118"
    islamic_source = (
        "Quran 25:63 (servants of Rahman walk humbly on earth); "
        "17:37 (do not walk with arrogance on the earth)"
    )
    SCHOLARLY_TIER = "TIER_2_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Tawadu Humility Gradient Regularization"
        self.framework = "Gradient descent with L2 regularization, Riemannian manifold learning, Fisher information"
        self.learning_rate = self.config.get("learning_rate", 0.01)
        self.default_tawadu = self.config.get("default_tawadu", 0.1)

    def get_mathematical_structures(self) -> List[str]:
        return [
            "L2-regularized gradient update: θ_new = θ - η(∇L + λ·θ)  [weight decay]",
            "Tawadu score: T = 1 / (1 + confidence²)  [inverse confidence weighting]",
            "Riemannian gradient: g̃ = G^{-1}∇L  [natural gradient via Fisher information]",
            "Fisher information: F_ij = E[∂²log p / ∂θ_i ∂θ_j]",
            "Humility penalty: P = λ · ||θ||_2²  [L2 norm of parameters]",
            "Overconfidence reduction: Δc = confidence - tawadu_score",
            "Learning stability: S = 1 / (1 + max(||g̃_i||))  [gradient norm stability]",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "θ_new = θ - η(∇L + λ_tawadu·θ)  [L2-regularized gradient update]",
            "Tawadu score T = 1/(1 + c²)  [c = model_confidence ∈ [0,1]]",
            "Natural gradient g̃ = G^{-1}∇L  [G = Fisher information matrix, approx diagonal]",
            "Humility penalty P = λ·||θ||₂²/2  [weight decay regularization]",
            "Overconfidence reduction = confidence × (1 - T)  [fraction of confidence removed]",
            "Learning stability = 1/(1 + max_grad_norm)  [damped by gradient magnitude]",
            "Regularized update magnitude: ||Δθ|| = η·||∇L + λ·θ||",
        ]

    def _tawadu_score(self, confidence: float) -> float:
        """Humility score: T = 1/(1 + c²). High confidence → low score."""
        c = max(0.0, min(1.0, confidence))
        return 1.0 / (1.0 + c ** 2)

    def _l2_norm(self, v: List[float]) -> float:
        return math.sqrt(sum(x ** 2 for x in v))

    def _regularized_update(
        self,
        gradient_norms: List[float],
        tawadu_coeff: float,
        confidence: float,
        eta: float = None,
    ) -> List[float]:
        """
        Compute regularized gradient updates: Δθ_i = -η · (g_i + λ·θ_i).
        Approximate θ_i ≈ g_i / ||g|| (unit-normalized parameter estimate).
        """
        if eta is None:
            eta = self.learning_rate
        n = len(gradient_norms)
        if n == 0:
            return []

        g_norm = self._l2_norm(gradient_norms)
        g_unit = [g / max(g_norm, 1e-9) for g in gradient_norms]

        # Tawadu-modulated coefficient
        t_score = self._tawadu_score(confidence)
        effective_lambda = tawadu_coeff * (1.0 - t_score + 1e-9)  # more humble → less regularization pressure

        updates = []
        for i in range(n):
            grad_i = gradient_norms[i]
            theta_i = g_unit[i]  # approximate parameter
            update_i = -eta * (grad_i + effective_lambda * theta_i)
            updates.append(update_i)
        return updates

    def _natural_gradient(self, gradients: List[float]) -> List[float]:
        """
        Approximate natural gradient: g̃_i = g_i / (F_ii + ε).
        Fisher information diagonal approximated as F_ii = g_i².
        """
        eps = 1e-6
        return [g / (g ** 2 + eps) for g in gradients]

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute tawadu humility gradient regularization.

        inputs:
            model_confidence: float (0-1)
            gradient_norms: list of floats
            tawadu_coefficient: float

        returns:
            regularized_update, humility_penalty, overconfidence_reduction,
            tawadu_score, learning_stability
        """
        model_confidence = float(inputs.get("model_confidence", 0.85))
        gradient_norms = [float(g) for g in inputs.get("gradient_norms", [0.5, 1.2, 0.3, 0.8, 0.1])]
        tawadu_coeff = float(inputs.get("tawadu_coefficient", self.default_tawadu))

        model_confidence = max(0.0, min(1.0, model_confidence))

        t_score = self._tawadu_score(model_confidence)
        reg_updates = self._regularized_update(gradient_norms, tawadu_coeff, model_confidence)
        natural_grads = self._natural_gradient(gradient_norms)

        # Humility penalty: L2 regularization term λ·||θ||²/2
        g_norm = self._l2_norm(gradient_norms)
        humility_penalty = tawadu_coeff * (g_norm ** 2) / 2.0

        # Overconfidence reduction: how much confidence is reduced by humility
        overconfidence_reduction = model_confidence * (1.0 - t_score)

        # Learning stability: inversely proportional to max gradient norm
        max_grad = max(abs(g) for g in gradient_norms) if gradient_norms else 0.0
        learning_stability = 1.0 / (1.0 + max_grad)

        return {
            "regularized_update": [round(u, 6) for u in reg_updates],
            "humility_penalty": round(humility_penalty, 6),
            "overconfidence_reduction": round(overconfidence_reduction, 6),
            "tawadu_score": round(t_score, 6),
            "learning_stability": round(learning_stability, 6),
            "model_confidence": model_confidence,
            "tawadu_coefficient": tawadu_coeff,
            "natural_gradient": [round(g, 6) for g in natural_grads],
            "gradient_l2_norm": round(g_norm, 6),
        }

    def verify(self) -> Dict:
        """Verify tawadu regularization mathematical properties."""
        checks = []

        # Tawadu score at confidence=0 → 1/(1+0) = 1.0
        t0 = self._tawadu_score(0.0)
        checks.append(f"Tawadu score at confidence=0 is 1.0: {t0:.6f} → {abs(t0 - 1.0) < 1e-9}")

        # Tawadu score at confidence=1 → 1/(1+1) = 0.5
        t1 = self._tawadu_score(1.0)
        checks.append(f"Tawadu score at confidence=1 is 0.5: {t1:.6f} → {abs(t1 - 0.5) < 1e-9}")

        # Tawadu score decreases as confidence increases (humility inversely proportional to confidence)
        t_low = self._tawadu_score(0.2)
        t_high = self._tawadu_score(0.8)
        monotone = t_low > t_high
        checks.append(f"Tawadu score decreasing in confidence: T(0.2)={t_low:.4f} > T(0.8)={t_high:.4f} → {monotone}")

        # Tawadu score in [0.5, 1.0] for confidence in [0,1]
        checks.append(f"Tawadu score ∈ [0.5, 1.0]: T(0)={t0:.4f}, T(1)={t1:.4f} → {0.5 <= t1 and t0 <= 1.0}")

        # Learning stability in (0,1]
        result = self.compute({})
        ls = result["learning_stability"]
        checks.append(f"Learning stability ∈ (0,1]: {ls:.4f} → {0.0 < ls <= 1.0}")

        # Humility penalty >= 0
        hp = result["humility_penalty"]
        checks.append(f"Humility penalty >= 0: {hp:.4f} → {hp >= 0.0}")

        # Overconfidence reduction in [0,1]
        ocr = result["overconfidence_reduction"]
        checks.append(f"Overconfidence reduction ∈ [0,1]: {ocr:.4f} → {0.0 <= ocr <= 1.0}")

        # Required output keys
        required = ["regularized_update", "humility_penalty", "overconfidence_reduction",
                    "tawadu_score", "learning_stability"]
        all_keys = all(k in result for k in required)
        checks.append(f"All output keys present → {all_keys}")

        valid = (
            abs(t0 - 1.0) < 1e-9
            and abs(t1 - 0.5) < 1e-9
            and monotone
            and 0.5 <= t1 and t0 <= 1.0
            and 0.0 < ls <= 1.0
            and hp >= 0.0
            and 0.0 <= ocr <= 1.0
            and all_keys
        )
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
