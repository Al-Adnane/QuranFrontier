
"""Combinatorial mapping via Parikh-style monoid homomorphisms."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any, Dict, Hashable, Iterable, List, Sequence, Tuple
import math


@dataclass
class ParikhHomomorphism:
    """
    pi: Sigma* -> N^{|Sigma|}
    Monoid homomorphism: pi(uv) = pi(u) + pi(v).
    Projection L = [1; w] gives (length, weighted sum) with rank <= 2.
    """
    alphabet: Tuple[Hashable, ...]
    weights: Dict[Hashable, float] | None = None

    def map(self, seq: Sequence[Hashable]) -> Dict[Hashable, int]:
        c = Counter(seq)
        return {a: int(c.get(a, 0)) for a in self.alphabet}

    def vector(self, seq: Sequence[Hashable]) -> List[int]:
        m = self.map(seq)
        return [m[a] for a in self.alphabet]

    def length(self, seq: Sequence[Hashable]) -> int:
        return len(seq)

    def weighted(self, seq: Sequence[Hashable]) -> float:
        m = self.map(seq)
        if not self.weights:
            return float(sum(m.values()))
        return float(sum(self.weights.get(a, 0.0) * m[a] for a in self.alphabet))

    def project_rank2(self, seq: Sequence[Hashable]) -> Tuple[int, float]:
        return self.length(seq), self.weighted(seq)

    def kernel_dim_note(self) -> str:
        n = len(self.alphabet)
        return f"rank(L)<=2 so dim ker(L) >= {max(0, n-2)} over Q for generic weights"


def sequence_to_parikh(seq: Sequence[Hashable]) -> Dict[Hashable, int]:
    return dict(Counter(seq))


def monoid_invariants(seqs: Iterable[Sequence[Hashable]]) -> Dict[str, Any]:
    """Invariants across a family of sequences (combinatorial fingerprinting)."""
    seqs = list(seqs)
    if not seqs:
        return {"n": 0}
    alpha = tuple(sorted({x for s in seqs for x in s}))
    hom = ParikhHomomorphism(alpha)
    vectors = [hom.vector(s) for s in seqs]
    lengths = [hom.length(s) for s in seqs]
    # pairwise L1 distances
    dists = []
    for i in range(len(vectors)):
        for j in range(i + 1, len(vectors)):
            dists.append(sum(abs(vectors[i][k] - vectors[j][k]) for k in range(len(alpha))))
    return {
        "alphabet_size": len(alpha),
        "n_sequences": len(seqs),
        "length_min": min(lengths),
        "length_max": max(lengths),
        "mean_L1_parikh_distance": (sum(dists) / len(dists)) if dists else 0.0,
        "kernel_note": hom.kernel_dim_note(),
        "status": "DESCRIPTIVE_INVARIANT",
        "disclaimer": "Structural fingerprint only — not a proof of a combinatorial conjecture.",
    }
