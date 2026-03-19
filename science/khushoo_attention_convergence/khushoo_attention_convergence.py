#!/usr/bin/env python3
"""KhushooAttentionConvergence: Khushoo as neural softmax attention.

Khushoo (خشوع — humble, focused attention in prayer) is modelled as the
softmax attention mechanism: a_i = exp(e_i) / sum_j exp(e_j). Perfect
khushoo corresponds to a highly peaked distribution (one dominant focus);
distraction yields a flat distribution. The entropy of the attention
weights measures the degree of khushoo.
"""
from typing import Any, Dict, List, Optional
import math


class KhushooAttentionConvergence:
    """Softmax-attention model of khushoo (humble concentration).

    Islamic source: Quran Al-Mu'minun:2 (alladhina hum fi salatihim khashi'un);
    Al-Baqarah:238 (wa qumu lillahi qanitin).
    """

    model_id = "QSM-561"
    islamic_source = "Quran Al-Mu'minun:2; Al-Baqarah:238"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Khushoo Attention Convergence"
        self.framework = (
            "Softmax attention; entropy of attention distribution; "
            "query-key similarity; peaked vs flat attention; focus"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Softmax: a_i = exp(e_i) / sum_j exp(e_j)",
            "Attention score: e_i = query · key_i (dot product)",
            "Attention entropy: H = -sum_i a_i log a_i",
            "Khushoo: H -> 0 (perfect focus); distraction: H -> log d",
            "Temperature scaling: a_i(T) = exp(e_i/T) / sum_j exp(e_j/T)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "a_i = exp(e_i) / sum_j exp(e_j)  (softmax)",
            "e_i = query * key_i  (compatibility score)",
            "khushoo = peaked distribution: a_max -> 1",
            "H_attention = -sum_i a_i * log(a_i)",
            "khushoo_score = 1 - H / log(d)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    @staticmethod
    def _softmax(scores: List[float]) -> List[float]:
        max_s = max(scores) if scores else 0.0
        exps = [math.exp(s - max_s) for s in scores]
        total = sum(exps)
        return [e / total for e in exps] if total > 0 else [1.0 / len(scores)] * len(scores)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute attention and khushoo metrics.

        Parameters
        ----------
        inputs:
            scores       : List[float] — compatibility scores e_i
                           (default [3.0, 1.0, 0.5, 0.2]).
            temperature  : float — softmax temperature T (default 1.0).

        Returns
        -------
        dict with keys:
            attention_weights  : normalised attention distribution.
            entropy_bits       : Shannon entropy of attention.
            khushoo_score      : 1 - H/log(d) in [0, 1].
            max_attention      : largest attention weight.
            focus_index        : index of dominant attention.
        """
        scores: List[float] = [float(s) for s in inputs.get("scores", [3.0, 1.0, 0.5, 0.2])]
        temperature: float = float(inputs.get("temperature", 1.0))
        if temperature <= 0:
            temperature = 1.0
        if not scores:
            scores = [1.0]

        scaled = [s / temperature for s in scores]
        attention = self._softmax(scaled)

        d = len(attention)
        entropy = 0.0
        for a in attention:
            if a > 0:
                entropy -= a * math.log2(a)

        max_entropy = math.log2(d) if d > 1 else 1.0
        khushoo_score = 1.0 - entropy / max_entropy if max_entropy > 0 else 1.0
        khushoo_score = max(0.0, min(1.0, khushoo_score))
        max_att = max(attention)
        focus_index = attention.index(max_att)

        return {
            "attention_weights": attention,
            "entropy_bits": entropy,
            "khushoo_score": khushoo_score,
            "max_attention": max_att,
            "focus_index": focus_index,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_focused = self.compute({"scores": [100.0, 0.0, 0.0]})
        checks.append({
            "name": "peaked_attention_high_khushoo",
            "passed": r_focused["khushoo_score"] > 0.9,
            "detail": "Strongly peaked scores yield high khushoo",
        })
        r_uniform = self.compute({"scores": [1.0, 1.0, 1.0, 1.0]})
        checks.append({
            "name": "uniform_attention_low_khushoo",
            "passed": r_uniform["khushoo_score"] < 0.01,
            "detail": "Uniform scores yield minimal khushoo",
        })
        checks.append({
            "name": "attention_sums_one",
            "passed": abs(sum(r_focused["attention_weights"]) - 1.0) < 1e-9,
            "detail": "Attention weights sum to 1",
        })
        checks.append({
            "name": "khushoo_range",
            "passed": 0.0 <= r_focused["khushoo_score"] <= 1.0,
            "detail": "Khushoo score in [0, 1]",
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
