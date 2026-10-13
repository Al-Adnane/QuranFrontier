"""Layer 2 — the recurring mathematical primitives.

Scanning the repository turns up a small set of mathematical operators that
recur across otherwise unrelated subsystems.  Each is defined once here as a
pure, total function with an explicit statement of its laws and a
``verify()`` proof.  The domains layer (layer 3) then only has to say
*which* primitive a subsystem is an instance of.

The primitives, with their repository witnesses:

============================================  =============================
primitive                                     witness in the repo
============================================  =============================
``confidence_product``                         ``products/claim_provenance``,
                                               ``products/reasoning_audit``
``dependable_fraction`` (BFT)                  ``islamic/qf_core/verify/qiraat_bft``,
                                               ``ALGORITHMS_PATENT_READY``
``exact_share`` (rational + awl/radd)          ``islamic/qf_core/fiqh/faraid``
``gini``                                       ``islamic/qf_core/fiqh/zakat``,
                                               patent taxation module
``shannon_entropy``                            ``research/science/entropy_tafsir_compression``
``cosine_similarity``                          embeddings, ``arabic_nlp``
``euler_characteristic``                       ``research/science/mizan_cosmic_balance_homology``
``kuramoto_order_parameter``                   ``research/science/dhikr_oscillatory_coherence``
``weighted_chain_hash``                        audit hashes across engines
============================================  =============================

Every primitive is registered in :data:`PRIMITIVE_REGISTRY` so that the model
layer can invoke it by name without importing each subsystem.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Callable, Dict, List, Optional, Sequence

try:  # numpy is present in this repo, but keep the module importable without it
    import numpy as _np
except Exception:  # pragma: no cover - defensive
    _np = None


# ── primitive 1: confidence product (weakest-link conjunction) ────────────

def confidence_product(weights: Sequence[float], cap: float = 1.0) -> float:
    """PRODUCT RULE.  ``C = prod_i w_i`` clipped to ``[0, cap]``.

    Law: monotone non-increasing in each ``w_i`` (dropping a step cannot raise
    confidence); ``C <= min_i w_i``; idempotent on all-ones (``C = 1`` when
    every step is certain).  Each ``w_i`` must lie in ``[0, 1]``.

    Witness: claim-provenance path confidence and reasoning-audit chain
    confidence both multiply step weights this way.
    """
    conf = 1.0
    for w in weights:
        if not 0.0 <= w <= 1.0:
            raise ValueError(f"weight {w!r} outside [0, 1]")
        conf *= w
    return min(conf, cap)


# ── primitive 2: dependable fraction (Byzantine fault tolerance) ──────────

def dependable_fraction(n: int) -> int:
    """BFT RULE.  Max faults tolerated: ``f = floor((n - 1) / 3)``.

    Law: certification (``certified``) holds iff faults ``<= f``.  This is the
    classical ``n > 3f`` bound used for isnad/qiraat corroboration.
    """
    if n <= 0:
        raise ValueError("n must be positive")
    return (n - 1) // 3


def bft_certified(n: int, faults: int) -> Dict[str, Any]:
    """Apply BFT: is a chain of ``n`` chains with ``faults`` dissenters sound?"""
    f = dependable_fraction(n)
    return {
        "n": n,
        "faults": faults,
        "f_tolerable": f,
        "certified": faults <= f,
        "ratio": round((n - faults) / n, 6) if n else 0.0,
    }


# ── primitive 3: exact share (rational arithmetic with awl/radd) ──────────

def exact_share(shares: Sequence[Fraction]) -> Dict[str, Any]:
    """EXACT-DIVISION RULE with two classical completions.

    Given fixed shares summing to ``s``:
      * awl  — if ``s > 1``, rescale every share by ``1/s`` (proportional
        reduction so the parts sum to exactly 1);
      * radd — if ``s < 1`` and no residuary heir, distribute the surplus
        ``1 - s`` pro rata across shares.

    Returns exact ``Fraction`` totals; ``total`` is always ``1`` after
    completion when either adjustment fires.  No floating point is used.
    """
    if not shares:
        return {"shares": [], "awl": False, "radd": False, "total": Fraction(0)}
    s = sum(shares, Fraction(0))
    if s > 1:
        scaled = [x / s for x in shares]
        return {"shares": scaled, "awl": True, "radd": False,
                "total": sum(scaled, Fraction(0))}
    if s < 1 and s > 0:
        surplus = Fraction(1) - s
        scaled = [x + surplus * (x / s) for x in shares]
        return {"shares": scaled, "awl": False, "radd": True,
                "total": sum(scaled, Fraction(0))}
    return {"shares": list(shares), "awl": False, "radd": False, "total": s}


# ── primitive 4: Gini inequality ──────────────────────────────────────────

def gini(values: Sequence[float]) -> float:
    """INEQUALITY RULE.  ``G = sum_{i,j} |x_i - x_j| / (2 n^2 mean)``.

    Law: ``G in [0, 1]``; ``G = 0`` iff all values equal; used to measure the
    redistribution a transfer (e.g. zakat) produces.
    """
    xs = [float(v) for v in values]
    n = len(xs)
    if n == 0:
        return 0.0
    mean = sum(xs) / n
    if mean == 0:
        return 0.0
    diff = sum(abs(a - b) for a in xs for b in xs)
    return diff / (2 * n * n * mean)


# ── primitive 5: Shannon entropy ──────────────────────────────────────────

def shannon_entropy(probs: Sequence[float], base: float = math.e) -> float:
    """ENTROPY RULE.  ``H = -sum p_i log p_i`` using natural log.

    Law: ``H >= 0``; maximal at the uniform distribution; zeros contribute
    nothing.  Normalises to ``base`` via ``log(p, base)``.
    """
    total = sum(probs)
    if total <= 0:
        return 0.0
    h = 0.0
    for p in probs:
        if p <= 0:
            continue
        q = p / total
        h -= q * (math.log(q) / math.log(base))
    return h


# ── primitive 6: cosine similarity ────────────────────────────────────────

def cosine_similarity(u: Sequence[float], v: Sequence[float]) -> float:
    """SIMILARITY RULE.  ``cos(u, v) = <u, v> / (||u|| ||v||)`` in ``[-1, 1]``.

    Law: symmetric, invariant to positive scaling, zero when orthogonal.
    Returns ``0.0`` when either vector is zero.
    """
    if len(u) != len(v):
        raise ValueError("vectors must have equal length")
    dot = sum(a * b for a, b in zip(u, v))
    nu = math.sqrt(sum(a * a for a in u))
    nv = math.sqrt(sum(b * b for b in v))
    if nu == 0 or nv == 0:
        return 0.0
    return dot / (nu * nv)


# ── primitive 7: Euler characteristic (homology balance) ──────────────────

def euler_characteristic(simplex_dims: Sequence[int]) -> int:
    """HOMOLOGY RULE.  ``chi = sum_n (-1)^n |C_n|`` over simplices by dimension.

    Law: for a triangulated surface, ``chi = beta_0 - beta_1 + beta_2``.
    ``balance_score = exp(-|chi|)`` in ``(0, 1]`` is maximal (1) at ``chi = 0``
    (a closed, balanced complex).  Witness: ``mizan_cosmic_balance_homology``.
    """
    chi = 0
    for n in simplex_dims:
        chi += (-1) ** n
    return chi


def balance_score(chi: int) -> float:
    """Convert an Euler characteristic to a balance in ``(0, 1]``."""
    return math.exp(-abs(chi))


# ── primitive 8: Kuramoto order parameter (synchrony) ─────────────────────

def kuramoto_order_parameter(phases: Sequence[float]) -> float:
    """SYNCHRONY RULE.  ``r = |(1/N) sum_j exp(i theta_j)|`` in ``[0, 1]``.

    Law: ``r = 1`` for identical phases (full coherence), ``r = 0`` for a
    uniform phase distribution.  Witness: ``dhikr_oscillatory_coherence``.
    """
    if not phases:
        return 0.0
    n = len(phases)
    re = sum(math.cos(t) for t in phases) / n
    im = sum(math.sin(t) for t in phases) / n
    return math.hypot(re, im)


# ── primitive 9: weighted chain hash (tamper detection) ───────────────────

def weighted_chain_hash(items: Sequence[Any]) -> str:
    """INTEGRITY RULE.  SHA-256 over an ordered, canonical-JSON list.

    Law: deterministic and order-sensitive; a single changed element changes
    the hash.  Witness: audit hashes across ``products/*`` engines.
    """
    payload = json.dumps(list(items), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


# ── primitive registry with self-verification ─────────────────────────────

@dataclass(frozen=True)
class Primitive:
    """A named mathematical primitive with its laws and a proof.

    Attributes:
        name: registry key.
        fn: the pure function.
        laws: human-readable statement of the invariants it satisfies.
        proof: a callable returning ``True`` when the laws are numerically
            satisfied on a canonical witness (used by ``verify_all``).
        dimension: the physical/semantic dimension of the output.
    """

    name: str
    fn: Callable[..., Any]
    laws: str
    proof: Callable[[], bool]
    dimension: str


def _proof_confidence() -> bool:
    w = [0.9, 0.8, 0.7]
    p = confidence_product(w)
    drop = confidence_product(w[:-1])
    return (abs(p - 0.504) < 1e-9) and (drop >= p) and (p <= min(w)) \
        and abs(confidence_product([1.0, 1.0]) - 1.0) < 1e-12


def _proof_bft() -> bool:
    return dependable_fraction(20) == 6 and bft_certified(20, 6)["certified"] \
        and not bft_certified(20, 7)["certified"]


def _proof_exact_share() -> bool:
    awl = exact_share([Fraction(1, 2), Fraction(1, 2), Fraction(1, 3)])
    radd = exact_share([Fraction(1, 4), Fraction(1, 6)])
    return awl["awl"] and awl["total"] == 1 \
        and radd["radd"] and radd["total"] == 1


def _proof_gini() -> bool:
    return gini([5, 5, 5, 5]) == 0.0 and gini([0, 0, 0, 10]) > 0.5


def _proof_entropy() -> bool:
    return abs(shannon_entropy([1, 1, 1, 1]) - math.log(4)) < 1e-9 \
        and shannon_entropy([1, 0, 0, 0]) == 0.0


def _proof_cosine() -> bool:
    return abs(cosine_similarity([1, 0], [1, 0]) - 1.0) < 1e-12 \
        and abs(cosine_similarity([1, 0], [0, 1])) < 1e-12


def _proof_euler() -> bool:
    # triangle boundary: 3 edges (dim 1) + 3 vertices (dim 0) -> chi = 0
    return euler_characteristic([0, 0, 0, 1, 1, 1]) == 0 \
        and abs(balance_score(0) - 1.0) < 1e-12


def _proof_kuramoto() -> bool:
    return abs(kuramoto_order_parameter([0.3, 0.3, 0.3]) - 1.0) < 1e-9 \
        and kuramoto_order_parameter([0.0, math.pi / 2, math.pi, 3 * math.pi / 2]) < 1e-9


def _proof_hash() -> bool:
    a = weighted_chain_hash(["x", "y"])
    b = weighted_chain_hash(["x", "y"])
    c = weighted_chain_hash(["x", "z"])
    return a == b and a != c and len(a) == 64


PRIMITIVE_REGISTRY: Dict[str, Primitive] = {
    "confidence_product": Primitive(
        "confidence_product", confidence_product,
        "C = prod w_i; monotone non-increasing in each w_i; C <= min w_i",
        _proof_confidence, "confidence in [0,1]"),
    "dependable_fraction": Primitive(
        "dependable_fraction", dependable_fraction,
        "f = floor((n-1)/3); certified iff faults <= f",
        _proof_bft, "fault count"),
    "exact_share": Primitive(
        "exact_share", exact_share,
        "exact rationals; awl rescales by 1/s so total = 1; radd returns surplus",
        _proof_exact_share, "rational share vector"),
    "gini": Primitive(
        "gini", gini,
        "G in [0,1]; G = 0 iff all values equal",
        _proof_gini, "inequality index"),
    "shannon_entropy": Primitive(
        "shannon_entropy", shannon_entropy,
        "H >= 0; maximal at uniform; H = 0 for a point mass",
        _proof_entropy, "nats"),
    "cosine_similarity": Primitive(
        "cosine_similarity", cosine_similarity,
        "symmetric; scale-invariant; in [-1,1]",
        _proof_cosine, "angle cosine"),
    "euler_characteristic": Primitive(
        "euler_characteristic", euler_characteristic,
        "chi = sum (-1)^n |C_n|; balance = exp(-|chi|) in (0,1]",
        _proof_euler, "topological invariant"),
    "kuramoto_order_parameter": Primitive(
        "kuramoto_order_parameter", kuramoto_order_parameter,
        "r in [0,1]; r = 1 iff phases identical",
        _proof_kuramoto, "synchrony"),
    "weighted_chain_hash": Primitive(
        "weighted_chain_hash", weighted_chain_hash,
        "deterministic; order-sensitive; single change alters hash",
        _proof_hash, "64-hex integrity digest"),
}


def verify_all() -> Dict[str, bool]:
    """Run every primitive's proof; returns ``name -> passed``."""
    return {name: bool(p.proof()) for name, p in PRIMITIVE_REGISTRY.items()}