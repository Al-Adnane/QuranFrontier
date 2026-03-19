#!/usr/bin/env python3
"""Ikhlas Sincerity Pure State (QSM-112)
Islamic Source: Quran 98:5 (worship Allah with sincere devotion); 39:3 (sincere religion belongs to Allah alone)
Math Framework: Quantum state theory, pure vs mixed states, density matrices, decoherence
"""
from typing import Any, Dict, List, Optional
import math


class IkhlasSincerityPureState:
    model_id = "QSM-112"
    islamic_source = "Quran 98:5 (sincere devotion); 39:3 (sincere religion belongs to Allah alone)"
    SCHOLARLY_TIER = "TIER_2_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Ikhlas Sincerity Pure State"
        self.framework = "Quantum state theory, density matrices, decoherence"
        self.sincere_label = self.config.get("sincere_label", "Allah")

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Density matrix: ρ = Σ_i w_i |ψ_i⟩⟨ψ_i|  (mixed state representation)",
            "Purity: P = Tr(ρ²) = Σ_i w_i²  (for orthogonal basis states)",
            "Pure state: P = 1 (single motive, complete ikhlas)",
            "Mixed state: P = 1/n (maximally mixed, n equal motives)",
            "Decoherence measure: D = 1 - Tr(ρ²)  (off-diagonal decay)",
            "Ikhlas score: I = w_sincere  (weight on sincere/Allah-directed motive)",
            "Riya contamination: R = 1 - w_sincere  (weight on show/ego motives)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "ρ = Σ_i w_i |ψ_i⟩⟨ψ_i|  [density matrix]",
            "Tr(ρ) = Σ_i w_i = 1  [normalization]",
            "Purity P = Tr(ρ²) = Σ_i w_i²  [purity measure]",
            "P ∈ [1/n, 1]  [bounds: 1/n maximally mixed, 1 pure]",
            "Ikhlas score I = w_{sincere}  [sincere motive weight]",
            "Decoherence D = 1 - P  [departure from pure state]",
            "Riya contamination = 1 - I  [ego/show contamination]",
        ]

    def _normalize_weights(self, weights: List[float]) -> List[float]:
        """Normalize weights to sum to 1."""
        total = sum(abs(w) for w in weights)
        if total == 0:
            n = len(weights)
            return [1.0 / n] * n
        return [abs(w) / total for w in weights]

    def _compute_purity(self, weights: List[float]) -> float:
        """Tr(ρ²) = Σ w_i² for diagonal density matrix."""
        return sum(w ** 2 for w in weights)

    def _density_matrix_trace(self, weights: List[float]) -> float:
        """Tr(ρ) = Σ w_i (should be 1.0 after normalization)."""
        return sum(weights)

    def _find_sincere_weight(self, intentions: List[Dict], weights: List[float]) -> float:
        """Find the weight assigned to the sincere/Allah-directed motive."""
        sincere_weight = 0.0
        for i, intent in enumerate(intentions):
            motivation = str(intent.get("motivation", "")).lower()
            if any(kw in motivation for kw in ["allah", "sincere", "ikhlas", "god", "divine", "worship", "duty"]):
                sincere_weight += weights[i]
        return sincere_weight

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute ikhlas (sincerity) as quantum state purity.

        inputs:
            intentions: list of dicts {'motivation': str, 'weight': float}

        returns:
            purity, density_matrix_trace, decoherence_measure, ikhlas_score, riya_contamination
        """
        intentions = inputs.get("intentions", [
            {"motivation": "Allah", "weight": 0.85},
            {"motivation": "reputation", "weight": 0.10},
            {"motivation": "social approval", "weight": 0.05},
        ])

        if not intentions:
            intentions = [{"motivation": "Allah", "weight": 1.0}]

        raw_weights = [float(intent.get("weight", 1.0)) for intent in intentions]
        weights = self._normalize_weights(raw_weights)

        purity = self._compute_purity(weights)
        trace = self._density_matrix_trace(weights)
        decoherence = 1.0 - purity
        ikhlas_score = self._find_sincere_weight(intentions, weights)
        riya_contamination = 1.0 - ikhlas_score

        n = len(weights)
        min_purity = 1.0 / n if n > 0 else 1.0

        return {
            "purity": round(purity, 6),
            "density_matrix_trace": round(trace, 6),
            "decoherence_measure": round(decoherence, 6),
            "ikhlas_score": round(ikhlas_score, 6),
            "riya_contamination": round(riya_contamination, 6),
            "n_intentions": n,
            "min_purity": round(min_purity, 6),
            "is_pure_state": purity > 0.99,
            "weights": weights,
        }

    def verify(self) -> Dict:
        """Verify mathematical properties of density matrix formalism."""
        checks = []

        # Pure state: single motive should give purity=1
        pure_inputs = {"intentions": [{"motivation": "Allah", "weight": 1.0}]}
        pure_result = self.compute(pure_inputs)
        checks.append(f"Pure state purity = 1.0: {pure_result['purity']:.4f} → {abs(pure_result['purity'] - 1.0) < 1e-9}")

        # Mixed state: equal motives should give purity=1/n
        n = 4
        mixed_inputs = {"intentions": [{"motivation": f"motive_{i}", "weight": 1.0} for i in range(n)]}
        mixed_result = self.compute(mixed_inputs)
        expected_min = 1.0 / n
        checks.append(f"Mixed state purity = 1/n={expected_min:.4f}: {mixed_result['purity']:.4f} → {abs(mixed_result['purity'] - expected_min) < 1e-6}")

        # Trace = 1 (normalization)
        checks.append(f"Density matrix trace = 1.0: {pure_result['density_matrix_trace']:.6f} → {abs(pure_result['density_matrix_trace'] - 1.0) < 1e-9}")

        # Purity bounds [1/n, 1]
        result = self.compute({})
        n_r = result["n_intentions"]
        min_p = 1.0 / n_r if n_r > 0 else 1.0
        checks.append(f"Purity in [1/n, 1]: {result['purity']:.4f} ∈ [{min_p:.4f}, 1.0] → {min_p <= result['purity'] <= 1.0 + 1e-9}")

        # Decoherence = 1 - purity
        dec_check = abs(result["decoherence_measure"] - (1.0 - result["purity"])) < 1e-9
        checks.append(f"Decoherence = 1 - purity → {dec_check}")

        # Ikhlas + Riya = 1
        riya_sum = abs(result["ikhlas_score"] + result["riya_contamination"] - 1.0) < 1e-9
        checks.append(f"Ikhlas + Riya_contamination = 1.0 → {riya_sum}")

        valid = (
            abs(pure_result["purity"] - 1.0) < 1e-9
            and abs(mixed_result["purity"] - expected_min) < 1e-6
            and abs(pure_result["density_matrix_trace"] - 1.0) < 1e-9
            and min_p <= result["purity"] <= 1.0 + 1e-9
            and dec_check
            and riya_sum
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
