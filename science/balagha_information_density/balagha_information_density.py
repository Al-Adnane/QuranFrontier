#!/usr/bin/env python3
"""BalaghaInformationDensity: Quranic eloquence measured via information theory.

Balagha (بلاغة) is the Islamic science of eloquence. Its highest expression is
ijaz al-Quran — the miraculous brevity-with-maximal-meaning of the Quran. This
module quantifies eloquence as the product of Shannon entropy (diversity of
content) and informational compression (economy of expression): high entropy
from few unique tokens = maximal eloquence.

H(X) = -Σ p(x) log₂ p(x)
"""
from typing import Any, Dict, List, Optional
import math
from collections import Counter


class BalaghaInformationDensity:
    """Information-theoretic model of Quranic eloquence (balagha).

    Islamic source: Quranic balagha (eloquence) — ijaz (brevity with maximal
    meaning); the miracle of the Quran resides in maximum semantic density
    achieved with minimum tokens.
    """

    model_id = "QSM-223"
    islamic_source = (
        "Quranic balagha (eloquence) — ijaz al-Quran: brevity with maximal meaning;"
        " classical Arabic rhetoric as codified in Dala'il al-I'jaz"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Information Density"
        self.framework = "Shannon entropy, mutual information, compression ratio"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Shannon entropy: H(X) = -Σ p(x) log₂ p(x)",
            "Compression ratio: C = |unique_tokens| / |total_tokens|",
            "Mutual information: I(X;Y) = H(X) + H(Y) - H(X,Y)",
            "Balagha score: H(X) × (1 - C) — high entropy + high compression",
            "Token probability: p(x) = count(x) / total_tokens",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H(X) = -Σ p(x) log₂ p(x)",
            "compression_ratio = len(unique) / len(total)",
            "mutual_info ≈ H(X) - H(X|context)  (approximated as H(bigrams))",
            "balagha_score = entropy × (1 - compression_ratio)",
            "unique_ratio = |unique_tokens| / |total_tokens|",
        ]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _entropy(self, tokens: List[str]) -> float:
        if not tokens:
            return 0.0
        n = len(tokens)
        counts = Counter(tokens)
        h = 0.0
        for c in counts.values():
            p = c / n
            if p > 0:
                h -= p * math.log2(p)
        return h

    def _bigram_entropy(self, tokens: List[str]) -> float:
        if len(tokens) < 2:
            return 0.0
        bigrams = [f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1)]
        return self._entropy(bigrams)

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute information-density metrics for a token sequence.

        Parameters
        ----------
        inputs:
            text_tokens : List[str] — tokenised text

        Returns
        -------
        dict with keys:
            entropy          : float — Shannon entropy (bits)
            unique_ratio     : float — fraction of unique tokens
            compression_ratio: float — unique/total
            mutual_info      : float — approximate mutual information
            balagha_score    : float — entropy × (1 - compression_ratio)
        """
        tokens: List[str] = inputs.get("text_tokens", ["in", "the", "name", "of", "God"])

        if not tokens:
            tokens = ["word"]

        n = len(tokens)
        unique = set(tokens)
        n_unique = len(unique)

        entropy = self._entropy(tokens)
        compression_ratio = n_unique / n
        unique_ratio = compression_ratio

        # Mutual information: approximate as difference between unigram and bigram entropy
        h_bigram = self._bigram_entropy(tokens)
        h_unigram = entropy
        mutual_info = max(0.0, 2 * h_unigram - h_bigram) if len(tokens) > 1 else 0.0

        # Balagha score: high entropy (rich content) with high compression (few words)
        # = 1 - compression_ratio means fewer unique tokens relative to total (repetition compresses)
        balagha_score = entropy * (1.0 - compression_ratio)

        return {
            "entropy": entropy,
            "unique_ratio": unique_ratio,
            "compression_ratio": compression_ratio,
            "mutual_info": mutual_info,
            "balagha_score": balagha_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Uniform distribution maximises entropy
        r_uniform = self.compute({"text_tokens": ["a", "b", "c", "d"]})
        r_repeated = self.compute({"text_tokens": ["a", "a", "a", "a"]})
        checks.append({
            "name": "uniform_higher_entropy",
            "passed": r_uniform["entropy"] > r_repeated["entropy"],
            "detail": "Uniform distribution has higher entropy than constant",
        })

        # Constant sequence → entropy = 0
        checks.append({
            "name": "constant_zero_entropy",
            "passed": abs(r_repeated["entropy"]) < 1e-9,
            "detail": "Repeated single token has zero entropy",
        })

        # Score non-negative
        r = self.compute({"text_tokens": ["in", "the", "name", "of", "God", "the", "the"]})
        checks.append({
            "name": "balagha_score_non_negative",
            "passed": r["balagha_score"] >= 0.0,
            "detail": "Balagha score is non-negative",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "balagha" in self.islamic_source.lower(),
            "detail": "Islamic grounding references balagha",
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
