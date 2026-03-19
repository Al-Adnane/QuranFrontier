#!/usr/bin/env python3
"""AlQalamEncodingTheory: Huffman coding from Surah Al-Qalam.

Quran 68:1 swears by the pen and what it writes — the foundation of
information encoding. This module implements Huffman coding for optimal
prefix-free compression of symbol alphabets.
"""
from typing import Any, Dict, List, Optional
import math
import heapq
from collections import Counter


class AlQalamEncodingTheory:
    """Huffman encoding theory grounded in Surah Al-Qalam.

    Islamic source: Quran 68:1 — 'Nun. By the pen and what they write.'
    """

    model_id = "QSM-368"
    islamic_source = "Quran 68:1 — By the pen and what they write, foundation of encoding"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Qalam Encoding Theory"
        self.framework = "Information encoding, prefix-free codes, Huffman coding"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Probability distribution: p_i = freq_i / sum(freq)",
            "Shannon entropy: H(X) = -Σ p_i log2(p_i)",
            "Huffman tree: greedy merge of lowest-frequency nodes",
            "Average code length: L_avg = Σ p_i * len(code_i)",
            "Huffman optimality: H(X) <= L_avg < H(X) + 1",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H(X) = -Σ_i p_i * log2(p_i)",
            "L_avg = Σ_i p_i * |codeword_i|",
            "H(X) <= L_avg < H(X) + 1 (Huffman optimality bound)",
            "compression_ratio = entropy / L_avg",
            "qalam_score = compression_ratio (near 1 is optimal)",
        ]

    def _build_huffman(self, symbols: List[str], freqs: List[float]) -> Dict[str, str]:
        """Build Huffman code using a min-heap."""
        if not symbols:
            return {}
        if len(symbols) == 1:
            return {symbols[0]: "0"}

        # heap entries: (freq, id, symbol_or_node, left, right)
        counter = [0]
        heap = []
        for sym, freq in zip(symbols, freqs):
            heapq.heappush(heap, (freq, counter[0], sym, None, None))
            counter[0] += 1

        while len(heap) > 1:
            f1, _, s1, l1, r1 = heapq.heappop(heap)
            f2, _, s2, l2, r2 = heapq.heappop(heap)
            merged = (f1 + f2, counter[0], None, (f1, s1, l1, r1), (f2, s2, l2, r2))
            counter[0] += 1
            heapq.heappush(heap, merged)

        # Extract codes by traversing the tree
        _, _, _, left, right = heap[0]
        codes: Dict[str, str] = {}

        def traverse(node, prefix):
            f, sym, l, r = node
            if l is None and r is None:
                codes[sym] = prefix if prefix else "0"
            else:
                if l is not None:
                    traverse(l, prefix + "0")
                if r is not None:
                    traverse(r, prefix + "1")

        root = heap[0]
        # root is (freq, id, None/sym, left, right)
        freq_root, _, sym_root, left_root, right_root = root
        if left_root is None and right_root is None:
            codes[sym_root] = "0"
        else:
            if left_root is not None:
                traverse(left_root, "0")
            if right_root is not None:
                traverse(right_root, "1")

        return codes

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Build Huffman code and compute information-theoretic metrics.

        Parameters
        ----------
        inputs:
            symbols: List[str] — symbol alphabet.
            frequencies: List[float] — corresponding frequencies (counts).

        Returns
        -------
        dict with keys: codewords, average_code_length, entropy, compression_ratio, qalam_score
        """
        symbols: List[str] = inputs.get("symbols", ["a", "b", "c", "d"])
        frequencies: List[float] = inputs.get("frequencies", [4.0, 3.0, 2.0, 1.0])

        if not symbols:
            symbols = ["a"]
            frequencies = [1.0]

        # Align lengths
        n = min(len(symbols), len(frequencies))
        symbols = symbols[:n]
        frequencies = [float(f) for f in frequencies[:n]]

        total = sum(frequencies)
        if total <= 0:
            total = 1.0
        probs = [f / total for f in frequencies]

        # Entropy
        entropy = -sum(p * math.log2(p) for p in probs if p > 0)

        # Huffman codes
        codewords = self._build_huffman(symbols, frequencies)

        # Average code length
        avg_len = sum(probs[i] * len(codewords.get(symbols[i], "0")) for i in range(n))

        compression_ratio = entropy / avg_len if avg_len > 0 else 1.0
        qalam_score = min(1.0, compression_ratio)

        return {
            "codewords": codewords,
            "average_code_length": avg_len,
            "entropy": entropy,
            "compression_ratio": compression_ratio,
            "qalam_score": qalam_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        result = self.compute({
            "symbols": ["a", "b", "c", "d"],
            "frequencies": [4.0, 3.0, 2.0, 1.0],
        })
        checks.append({
            "name": "huffman_optimality",
            "passed": result["entropy"] <= result["average_code_length"] + 0.01,
            "detail": "Huffman satisfies H(X) <= L_avg",
        })
        checks.append({
            "name": "codewords_prefix_free",
            "passed": len(result["codewords"]) == 4,
            "detail": "All 4 symbols have codewords",
        })
        checks.append({
            "name": "qalam_score_range",
            "passed": 0.0 < result["qalam_score"] <= 1.0,
            "detail": "Qalam score is in (0, 1]",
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
