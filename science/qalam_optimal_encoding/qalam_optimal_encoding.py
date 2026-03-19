#!/usr/bin/env python3
"""QalamOptimalEncoding: The Pen as optimal prefix-free encoding.

Qalam (قلم) — the Divine Pen — inscribes all knowledge with perfect
efficiency. This is modelled as optimal Huffman prefix-free encoding: the
most efficient lossless compression of a message. Shannon entropy H(X) is
the theoretical lower bound on average code length, achieved by Huffman
coding when symbol probabilities are dyadic.
"""
import math
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple


class _HuffmanNode:
    """Node in a Huffman tree."""
    __slots__ = ("symbol", "freq", "left", "right")

    def __init__(self, symbol, freq, left=None, right=None):
        self.symbol = symbol
        self.freq = freq
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq


def _build_huffman(freq_map: Dict) -> Optional[_HuffmanNode]:
    """Build Huffman tree from frequency map using a simple sort-based heap."""
    if not freq_map:
        return None

    # Use sorted list as a min-priority queue
    nodes = sorted([_HuffmanNode(s, f) for s, f in freq_map.items()], key=lambda n: n.freq)

    if len(nodes) == 1:
        root = _HuffmanNode(None, nodes[0].freq, left=nodes[0])
        return root

    while len(nodes) > 1:
        # Pop two smallest
        left = nodes.pop(0)
        right = nodes.pop(0)
        merged = _HuffmanNode(None, left.freq + right.freq, left, right)
        # Insert in sorted position
        inserted = False
        for i, n in enumerate(nodes):
            if merged.freq <= n.freq:
                nodes.insert(i, merged)
                inserted = True
                break
        if not inserted:
            nodes.append(merged)

    return nodes[0]


def _get_codes(node: Optional[_HuffmanNode], prefix: str = "", codes: Dict = None) -> Dict:
    if codes is None:
        codes = {}
    if node is None:
        return codes
    if node.symbol is not None:
        codes[node.symbol] = prefix if prefix else "0"
        return codes
    _get_codes(node.left, prefix + "0", codes)
    _get_codes(node.right, prefix + "1", codes)
    return codes


class QalamOptimalEncoding:
    """Huffman optimal encoding model grounded in Quran 68:1.

    Islamic source: Quran 68:1 — 'By the Pen (Qalam) and what they inscribe
    (wa ma yasturun).' The Pen inscribes with perfect efficiency — every bit
    is meaningful.
    """

    model_id = "QSM-446"
    islamic_source = (
        "Quran 68:1 — 'By the Pen (Qalam) and what they inscribe "
        "(wa ma yasturun)'"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qalam Optimal Encoding"
        self.framework = "Optimal prefix-free encoding, Shannon entropy"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Shannon entropy: H(X) = -Σ p_i log₂ p_i",
            "Huffman code: optimal prefix-free code",
            "Average length: L_avg = Σ p_i l_i",
            "Kraft inequality: Σ 2^{-l_i} ≤ 1",
            "Compression ratio: r = H(X) / L_avg",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H(X) = -Σ p_i log₂ p_i  (Shannon entropy)",
            "L_avg = Σ p_i l_i ≥ H(X)  (average code length lower bound)",
            "compression_ratio = n * log₂(alphabet) / total_bits",
            "redundancy = L_avg - H(X)",
            "qalam_score = H(X) / (L_avg + ε)  ≤ 1",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Build Huffman code for message and compute encoding metrics.

        Parameters
        ----------
        inputs:
            message : str — text to encode (default: 'bismillah')

        Returns
        -------
        dict with keys:
            huffman_tree     : dict mapping symbol -> code string
            avg_bits         : float — average bits per symbol
            entropy          : float — Shannon entropy
            compression_ratio: float
            qalam_score      : float
        """
        message: str = inputs.get("message", "bismillah")
        if not message:
            message = "a"

        freq_counter = Counter(message)
        total = len(message)
        freq_map = {s: c for s, c in freq_counter.items()}
        prob_map = {s: c / total for s, c in freq_map.items()}

        # Shannon entropy
        entropy = -sum(p * math.log2(p) for p in prob_map.values() if p > 0)

        # Build Huffman tree and get codes
        root = _build_huffman(freq_map)
        codes = _get_codes(root)

        # Average code length
        avg_bits = sum(prob_map[s] * len(codes.get(s, "0")) for s in prob_map)

        # Compression ratio vs naive fixed-length encoding
        alphabet_size = len(prob_map)
        if alphabet_size > 1:
            naive_bits = math.ceil(math.log2(alphabet_size))
        else:
            naive_bits = 1
        compression_ratio = naive_bits / (avg_bits + 1e-12) if avg_bits > 0 else 1.0
        compression_ratio = min(compression_ratio, 10.0)  # cap

        # Qalam score: closeness to entropy limit
        qalam_score = entropy / (avg_bits + 1e-12)
        qalam_score = max(0.0, min(1.0, qalam_score))

        return {
            "huffman_tree": codes,
            "avg_bits": avg_bits,
            "entropy": entropy,
            "compression_ratio": compression_ratio,
            "qalam_score": qalam_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: avg_bits >= entropy (Shannon lower bound)
        r1 = self.compute({"message": "aabbccdd"})
        checks.append({
            "name": "shannon_bound",
            "passed": r1["avg_bits"] >= r1["entropy"] - 1e-9,
            "detail": "Average code length ≥ Shannon entropy",
        })

        # Check 2: single-symbol message has entropy 0
        r2 = self.compute({"message": "aaaa"})
        checks.append({
            "name": "uniform_zero_entropy",
            "passed": abs(r2["entropy"]) < 1e-9,
            "detail": "All-same-symbol message has zero entropy",
        })

        # Check 3: qalam_score in (0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 < r1["qalam_score"] <= 1.0,
            "detail": "Qalam score is in valid range",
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
