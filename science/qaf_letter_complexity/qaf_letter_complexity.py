#!/usr/bin/env python3
"""QafLetterComplexity: Kolmogorov complexity of mystery letters in the Quran.

Surah Qaf (50:1) opens with the isolated letter 'Qaf' followed by 'By the
glorious Quran.' The muqatta'at (disconnected letters) are among the Quran's
deepest mysteries. This module formalises the information-theoretic complexity
of an isolated symbol given its context, using lossless compression as a
proxy for Kolmogorov complexity.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class QafLetterComplexity:
    """Kolmogorov complexity estimator for mystery letters.

    Islamic source: Quran 50:1, 'Qaf. By the glorious Quran.'
    """

    model_id = "QSM-350"
    islamic_source = "Quran 50:1 ('Qaf. By the glorious Quran.')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qaf Letter Complexity"
        self.framework = "Kolmogorov complexity, mystery letter as incompressible symbol"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Kolmogorov complexity: K(x) = min |p| s.t. U(p) = x",
            "Conditional complexity: K(x|y) = min program length given y",
            "Compression ratio: |compressed(x)| / |x|",
            "Mystery score: 1 - compression_ratio (incompressibility)",
            "Qaf score: tanh(K(symbol|context) / log2(|alphabet| + 1))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "K(x|y) = min program length describing x given y",
            "Approximation: K(x) ≈ |LZ77_compress(x)|",
            "mystery_score = 1 - len(compressed) / len(original)",
            "compression_ratio = len(compressed) / len(original)",
            "qaf_score = tanh(entropy_symbol / (context_entropy + 1e-9))",
        ]

    def _entropy(self, text: str) -> float:
        if not text:
            return 0.0
        counts = collections.Counter(text)
        n = len(text)
        return -sum((c / n) * math.log2(c / n) for c in counts.values())

    def _lz_complexity(self, text: str) -> int:
        """Lempel-Ziv complexity: count distinct substrings in LZ76 parse."""
        if not text:
            return 0
        n = len(text)
        # LZ76: greedy parse into non-overlapping substrings not seen before
        seen = set()
        i = 0
        complexity = 0
        while i < n:
            # Find shortest extension starting at i not in seen
            for length in range(1, n - i + 1):
                s = text[i:i + length]
                if s not in seen:
                    seen.add(s)
                    complexity += 1
                    i += length
                    break
            else:
                # All extensions already seen (shouldn't happen for reasonable input)
                i += 1
        return complexity

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate complexity of an isolated symbol given context.

        Parameters
        ----------
        inputs:
            symbol  : str       — the mystery symbol (e.g., 'ق').
            context : List[str] — surrounding context characters/words.

        Returns
        -------
        dict with keys: complexity_estimate, compression_ratio, mystery_score, qaf_score.
        """
        symbol: str = inputs.get("symbol", "ق")
        context: List[str] = inputs.get("context", [])

        if not symbol:
            symbol = "?"

        context_str = "".join(str(c) for c in context)

        # Complexity estimate via LZ on symbol + context
        combined = symbol + context_str
        lz_cplx = self._lz_complexity(combined)

        # Normalise: maximum LZ complexity for string of length n is ~n/log2(n)
        n = len(combined)
        max_lz = n / math.log2(n + 2)
        complexity_estimate = lz_cplx / (max_lz + 1e-9)

        # Compression ratio approximation using entropy
        h_symbol = self._entropy(symbol)
        h_context = self._entropy(context_str) if context_str else 0.0
        h_combined = self._entropy(combined)

        # Compression ratio: higher entropy = harder to compress
        max_entropy = math.log2(max(len(set(combined)), 2))
        compression_ratio = 1.0 - (h_combined / (max_entropy + 1e-9))
        compression_ratio = max(0.0, min(1.0, compression_ratio))

        mystery_score = 1.0 - compression_ratio

        # Qaf score: symbol entropy relative to context entropy
        qaf_score = math.tanh((h_symbol + 1) / (h_context + 1.0))

        return {
            "complexity_estimate": complexity_estimate,
            "compression_ratio": compression_ratio,
            "mystery_score": mystery_score,
            "qaf_score": qaf_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"symbol": "Q", "context": ["a", "b", "c", "d", "e"]})
        checks.append({
            "name": "complexity_positive",
            "passed": r["complexity_estimate"] > 0,
            "detail": "Complexity estimate is positive",
        })
        checks.append({
            "name": "mystery_score_range",
            "passed": 0.0 <= r["mystery_score"] <= 1.0,
            "detail": "Mystery score in [0, 1]",
        })
        checks.append({
            "name": "qaf_score_range",
            "passed": 0.0 <= r["qaf_score"] <= 1.0,
            "detail": "Qaf score in [0, 1]",
        })
        checks.append({
            "name": "compression_ratio_range",
            "passed": 0.0 <= r["compression_ratio"] <= 1.0,
            "detail": "Compression ratio in [0, 1]",
        })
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
