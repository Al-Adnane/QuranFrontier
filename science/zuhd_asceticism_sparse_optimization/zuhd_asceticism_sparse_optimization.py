#!/usr/bin/env python3
"""Zuhd Asceticism Sparse Optimization (QSM-115)
Islamic Source: Hadith: "Be in the world as a stranger or wayfarer" (Bukhari); Quran 57:20 (life is play and amusement)
Math Framework: L1 regularization (LASSO), sparse signal recovery, soft thresholding, basis pursuit
"""
from typing import Any, Dict, List, Optional
import math


class ZuhdAsceticismSparseOptimization:
    model_id = "QSM-115"
    islamic_source = (
        "Hadith: 'Be in the world as a stranger or wayfarer' (Bukhari 6416); "
        "Quran 57:20 (life of this world is play and amusement)"
    )
    SCHOLARLY_TIER = "TIER_2_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Zuhd Asceticism Sparse Optimization"
        self.framework = "L1 regularization (LASSO), sparse signal recovery, basis pursuit"
        self.default_lambda = self.config.get("default_lambda", 0.5)

    def get_mathematical_structures(self) -> List[str]:
        return [
            "LASSO objective: min_{x} (1/2)||x - d||_2^2 + λ||x||_1",
            "Soft thresholding: x*_i = sign(d_i) · max(|d_i| - λ, 0)",
            "Sparsity: ||x*||_0 = #{i : |d_i| > λ}  (number of active desires)",
            "L1 norm (zuhd index): ||x*||_1 = Σ_i max(|d_i| - λ, 0)",
            "Dunya attachment: ||x*||_2^2 / (||d||_2^2 + ε)",
            "Spiritual clarity: 1 - ||x*||_0 / n  (fraction of zeroed desires)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "x*_i = sign(d_i) · max(|d_i| - λ, 0)  [soft thresholding / proximal operator of L1]",
            "Zuhd index = ||x*||_1 / (||d||_1 + ε)  [normalized total residual desire]",
            "Spiritual clarity = 1 - (active desires / total desires)",
            "Dunya attachment = ||x*||_2 / (||d||_2 + ε)  [normalized residual desire norm]",
            "Thresholding gap = λ (desires below λ are fully suppressed)",
            "LASSO optimality condition: d_i - x*_i ∈ λ · ∂||x*_i||_1",
        ]

    def _soft_threshold(self, value: float, lam: float) -> float:
        """Proximal operator of L1 norm: soft thresholding."""
        sign = 1.0 if value >= 0 else -1.0
        return sign * max(abs(value) - lam, 0.0)

    def _l1_norm(self, x: List[float]) -> float:
        return sum(abs(v) for v in x)

    def _l2_norm(self, x: List[float]) -> float:
        return math.sqrt(sum(v ** 2 for v in x))

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute zuhd sparse optimization.

        inputs:
            desires: list of floats (desire intensities, can be positive or negative)
            lambda_zuhd: float (regularization / asceticism strength; higher = more suppression)

        returns:
            active_desires, sparse_solution, zuhd_index, spiritual_clarity, dunya_attachment
        """
        desires = inputs.get("desires", [2.5, 0.3, 1.8, 0.1, 3.2, 0.05, 0.9])
        lambda_zuhd = float(inputs.get("lambda_zuhd", self.default_lambda))

        desires = [float(d) for d in desires]

        # Apply soft thresholding
        sparse_solution = [self._soft_threshold(d, lambda_zuhd) for d in desires]

        # Active desires (nonzero after thresholding)
        active_desires = [(i, desires[i], sparse_solution[i])
                          for i in range(len(desires)) if sparse_solution[i] != 0.0]

        n = len(desires)
        n_active = len(active_desires)

        eps = 1e-9
        l1_original = self._l1_norm(desires)
        l1_sparse = self._l1_norm(sparse_solution)
        l2_original = self._l2_norm(desires)
        l2_sparse = self._l2_norm(sparse_solution)

        zuhd_index = 1.0 - (l1_sparse / max(l1_original, eps))
        spiritual_clarity = 1.0 - (n_active / n) if n > 0 else 1.0
        dunya_attachment = l2_sparse / max(l2_original, eps)

        return {
            "active_desires": active_desires,
            "sparse_solution": [round(x, 6) for x in sparse_solution],
            "zuhd_index": round(zuhd_index, 6),
            "spiritual_clarity": round(spiritual_clarity, 6),
            "dunya_attachment": round(dunya_attachment, 6),
            "lambda_zuhd": lambda_zuhd,
            "n_desires_total": n,
            "n_desires_active": n_active,
            "l1_original": round(l1_original, 6),
            "l1_sparse": round(l1_sparse, 6),
        }

    def verify(self) -> Dict:
        """Verify soft thresholding and sparse optimization properties."""
        checks = []

        # Soft threshold: value below lambda → 0
        st_below = self._soft_threshold(0.3, 0.5)
        checks.append(f"Soft threshold: 0.3 < λ=0.5 → 0.0: {st_below:.6f} → {st_below == 0.0}")

        # Soft threshold: value above lambda → shrunk
        st_above = self._soft_threshold(1.5, 0.5)
        expected = 1.0
        checks.append(f"Soft threshold: 1.5 - 0.5 = 1.0: {st_above:.6f} → {abs(st_above - expected) < 1e-9}")

        # Negative value handled correctly
        st_neg = self._soft_threshold(-1.5, 0.5)
        checks.append(f"Negative soft threshold: -1.5 + 0.5 = -1.0: {st_neg:.6f} → {abs(st_neg - (-1.0)) < 1e-9}")

        # High lambda → all zeroed (very ascetic)
        result_high = self.compute({"desires": [0.1, 0.2, 0.3], "lambda_zuhd": 10.0})
        checks.append(f"High lambda → all desires zeroed: n_active={result_high['n_desires_active']} → {result_high['n_desires_active'] == 0}")

        # Zuhd index in [0,1]
        result = self.compute({})
        zi = result["zuhd_index"]
        checks.append(f"Zuhd index ∈ [0,1]: {zi:.4f} → {0.0 <= zi <= 1.0 + 1e-9}")

        # Spiritual clarity in [0,1]
        sc = result["spiritual_clarity"]
        checks.append(f"Spiritual clarity ∈ [0,1]: {sc:.4f} → {0.0 <= sc <= 1.0 + 1e-9}")

        # Dunya attachment in [0,1]
        da = result["dunya_attachment"]
        checks.append(f"Dunya attachment ∈ [0,1]: {da:.4f} → {0.0 <= da <= 1.0 + 1e-9}")

        # Required output keys
        required = ["active_desires", "sparse_solution", "zuhd_index", "spiritual_clarity", "dunya_attachment"]
        all_keys = all(k in result for k in required)
        checks.append(f"All output keys present → {all_keys}")

        valid = (
            st_below == 0.0
            and abs(st_above - 1.0) < 1e-9
            and abs(st_neg - (-1.0)) < 1e-9
            and result_high["n_desires_active"] == 0
            and 0.0 <= zi <= 1.0 + 1e-9
            and 0.0 <= sc <= 1.0 + 1e-9
            and 0.0 <= da <= 1.0 + 1e-9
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
