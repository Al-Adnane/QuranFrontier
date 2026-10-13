"""Layer 3 — the domain operator algebra.

Each subsystem of QuranFrontier is modelled as a **domain**: a typed operator
that consumes a request context and produces a :class:`DomainResult` whose
numeric payload is computed by one or more of the primitives in layer 2.

DEFINITION 3.1 (Domain).  A domain ``d`` is a tuple
``(name, layer, primitives, operator, citation, tier)`` where ``operator`` is
a pure map ``context -> Dict[str, float]``.

The point of the algebra is that heterogeneous subsystems become comparable:
a fiqh rule and a hadith model both emit a bounded ``[0, 1]`` signal built
from named primitives, so the model layer (layer 4) can fuse them.

Tiers follow the repository's own epistemic vocabulary (``research/science/__init__.py``):

* ``RULE`` — formula derived from primary text (``islamic/qf_core/fiqh``).
* ``VERIFY`` — established method applied to transmission (``islamic/qf_core/verify``).
* ``ENGINE`` — audit/reasoning engine with a fixed scoring rule.
* ``MODEL`` — a science/ domain model (proposed framework).
* ``LOGIC`` — a comparative formal-logic network (islamic/traditions/).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Callable, Dict, List, Optional

from research.science.ai.unified_model.primitives import (
    balance_score,
    bft_certified,
    confidence_product,
    cosine_similarity,
    dependable_fraction,
    euler_characteristic,
    exact_share,
    gini,
    kuramoto_order_parameter,
    shannon_entropy,
)


@dataclass
class DomainResult:
    """Output of a single domain operator.

    Attributes:
        domain: domain name.
        signals: named numeric outputs, each in a documented range.  Some are
            bounded *quality* signals (higher is better, in ``[0, 1]``) and
            some are raw *measurements* (a Gini value, an entropy, an Euler
            characteristic) that must not be read as quality.
        confidence: the domain's own confidence in ``[0, 1]``.
        score_signals: names in ``signals`` that are bounded quality signals;
            :meth:`scalar` aggregates only these.  Defaults to every signal.
        evidence: free-form provenance entries.
        primitive_trace: which primitives contributed to ``signals``.
    """

    domain: str
    signals: Dict[str, float]
    confidence: float
    score_signals: List[str] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)
    primitive_trace: List[str] = field(default_factory=list)

    def quality_values(self) -> List[float]:
        """Return the bounded quality signals used for fusion."""
        chosen = self.score_signals or list(self.signals)
        return [self.signals[k] for k in chosen if k in self.signals]

    def scalar(self) -> float:
        """Fuse the quality signals via the geometric mean, clipped to ``[0,1]``.

        The geometric mean (rather than the arithmetic mean) enforces the
        weakest-link property: a single zero quality signal forces the scalar
        to zero.  Raw measurements are excluded by declaring ``score_signals``.
        """
        vals = [min(1.0, max(0.0, v)) for v in self.quality_values()]
        if not vals:
            return 0.0
        prod = 1.0
        for v in vals:
            prod *= v
        return prod ** (1.0 / len(vals))


@dataclass
class Domain:
    """A subsystem as a typed operator over the primitives.

    Attributes:
        name: registry key.
        layer: base-space layer this domain belongs to (see core.RepositoryModel).
        primitives: names of primitives this domain instantiates.
        operator: ``context -> Dict[str, float]``.
        citation: the primary source or module this domain formalises.
        tier: epistemic tier (RULE / VERIFY / ENGINE / MODEL / LOGIC).
    """

    name: str
    layer: str
    primitives: List[str]
    operator: Callable[[Dict[str, Any]], DomainResult]
    citation: str
    tier: str


# ── domain operators ──────────────────────────────────────────────────────

def _op_faraid(ctx: Dict[str, Any]) -> DomainResult:
    """Inheritance: embed fixed shares in the exact-share primitive.

    Context: ``shares`` (list of ``Fraction`` or ints).  The operator applies
    awl/radd and reports a bounded balance signal ``1 - |total - 1|``.
    """
    raw = ctx.get("shares", [Fraction(1, 2), Fraction(1, 2), Fraction(1, 3)])
    shares = [x if isinstance(x, Fraction) else Fraction(x) for x in raw]
    res = exact_share(shares)
    total = res["total"]
    balance = max(0.0, 1.0 - abs(float(total) - 1.0))
    signals = {
        "share_balance": round(balance, 6),
        "awl": 1.0 if res["awl"] else 0.0,
        "radd": 1.0 if res["radd"] else 0.0,
    }
    return DomainResult(
        domain="faraid", signals=signals, confidence=balance,
        score_signals=["share_balance"],
        evidence=[f"total={total}", f"shares={[str(s) for s in res['shares']]}"],
        primitive_trace=["exact_share"],
    )


def _op_zakat(ctx: Dict[str, Any]) -> DomainResult:
    """Zakat: redistribution measured by the Gini primitive.

    Context: ``before`` (wealth list), ``rate`` (default the 2.5% rule),
    ``nisab`` (default 0), ``redistribute`` (default True).  When
    ``redistribute`` is set, collected zakat is transferred evenly to the
    poorest half — the redistribution the rule actually produces.  Signal
    ``purification`` = relative Gini reduction in ``[0, 1]``.
    """
    before = [float(w) for w in ctx.get("before",
                                        [1_000, 10_000, 100_000, 1_000_000])]
    rate = float(ctx.get("rate", 0.025))
    nisab = float(ctx.get("nisab", 0.0))
    after = [w - (rate * w if w > nisab else 0.0) for w in before]
    if ctx.get("redistribute", True) and before:
        collected = sum(b - a for b, a in zip(before, after))
        order = sorted(range(len(after)), key=lambda i: after[i])
        recipients = order[: max(1, len(order) // 2)]
        share = collected / len(recipients) if recipients else 0.0
        for i in recipients:
            after[i] += share
    g0, g1 = gini(before), gini(after)
    purification = (g0 - g1) / g0 if g0 > 0 else 0.0
    signals = {
        "gini_before": round(g0, 6),
        "gini_after": round(g1, 6),
        "purification": round(max(0.0, min(1.0, purification)), 6),
    }
    return DomainResult(
        domain="zakat", signals=signals, confidence=1.0,
        score_signals=["purification"],
        evidence=[f"collected={round(sum(b - a for b, a in zip(before, after)), 2)}"],
        primitive_trace=["gini"],
    )


def _op_qiraat(ctx: Dict[str, Any]) -> DomainResult:
    """Qiraat/isnad transmission: BFT certification primitive.

    Context: ``n`` (independent chains), ``faults`` (dissenting chains).
    Signal ``consensus`` = agreeing fraction.
    """
    n = int(ctx.get("n", 20))
    faults = int(ctx.get("faults", 0))
    res = bft_certified(n, faults)
    signals = {
        "consensus": round(res["ratio"], 6),
        "certified": 1.0 if res["certified"] else 0.0,
    }
    return DomainResult(
        domain="qiraat", signals=signals, confidence=res["ratio"],
        score_signals=["consensus", "certified"],
        evidence=[f"f_tolerable={res['f_tolerable']}"],
        primitive_trace=["dependable_fraction"],
    )


def _op_claim_provenance(ctx: Dict[str, Any]) -> DomainResult:
    """Claim provenance: product of per-source weights (weakest link).

    Context: ``weights`` (list of step weights in ``[0, 1]``).
    """
    weights = [float(w) for w in ctx.get("weights", [0.9, 0.8, 0.75])]
    conf = confidence_product(weights)
    signals = {
        "min_path": round(min(weights), 6),
        "chain_confidence": round(conf, 6),
        "dispersion": round(max(weights) - min(weights), 6),
    }
    return DomainResult(
        domain="claim_provenance", signals=signals, confidence=conf,
        score_signals=["chain_confidence"],
        evidence=[f"n_paths={len(weights)}"],
        primitive_trace=["confidence_product"],
    )


def _op_reasoning_audit(ctx: Dict[str, Any]) -> DomainResult:
    """Reasoning audit: product of per-step confidences (weakest link)."""
    steps = [float(c) for c in ctx.get("steps", [0.95, 0.9, 0.8])]
    conf = confidence_product(steps)
    signals = {
        "weakest_step": round(min(steps), 6),
        "chain_confidence": round(conf, 6),
    }
    return DomainResult(
        domain="reasoning_audit", signals=signals, confidence=conf,
        score_signals=["chain_confidence"],
        evidence=[f"n_steps={len(steps)}"],
        primitive_trace=["confidence_product"],
    )


def _op_ihsan_topology(ctx: Dict[str, Any]) -> DomainResult:
    """Homology balance: Euler characteristic of a simplicial complex.

    Context: ``simplex_dims`` (dimension of each simplex).  Signal
    ``balance`` = ``exp(-|chi|)`` in ``(0, 1]``.
    """
    dims = [int(d) for d in ctx.get("simplex_dims", [0, 0, 0, 1, 1, 1])]
    chi = euler_characteristic(dims)
    bal = balance_score(chi)
    signals = {"balance": round(bal, 6), "euler_characteristic": float(chi)}
    return DomainResult(
        domain="ihsan_topology", signals=signals, confidence=bal,
        score_signals=["balance"],
        evidence=[f"chi={chi}"], primitive_trace=["euler_characteristic"],
    )


def _op_dhikr_coherence(ctx: Dict[str, Any]) -> DomainResult:
    """Dhikr synchrony: Kuramoto order parameter over phases.

    Context: ``phases`` (radians).
    """
    phases = [float(p) for p in ctx.get("phases", [0.0, 0.1, 0.2, 0.15])]
    r = kuramoto_order_parameter(phases)
    signals = {"coherence": round(r, 6)}
    return DomainResult(
        domain="dhikr_coherence", signals=signals, confidence=r,
        score_signals=["coherence"],
        evidence=[f"n_oscillators={len(phases)}"],
        primitive_trace=["kuramoto_order_parameter"],
    )


def _op_interpretation(ctx: Dict[str, Any]) -> DomainResult:
    """Interpretation scan: entropy of the reading distribution.

    Context: ``probabilities`` over candidate interpretations.  Low entropy =
    strong consensus on one reading.  Signal ``focus`` = 1 - H/H_max.
    """
    import math
    p = [float(x) for x in ctx.get("probabilities", [0.7, 0.2, 0.1])]
    h = shannon_entropy(p)
    hmax = math.log(len(p)) if len(p) > 1 else 1.0
    focus = 1.0 - (h / hmax if hmax > 0 else 0.0)
    signals = {"entropy": round(h, 6), "focus": round(max(0.0, min(1.0, focus)), 6)}
    return DomainResult(
        domain="interpretation", signals=signals,
        confidence=max(0.0, min(1.0, focus)),
        score_signals=["focus"],
        evidence=[f"n_readings={len(p)}"], primitive_trace=["shannon_entropy"],
    )


def _op_analogy(ctx: Dict[str, Any]) -> DomainResult:
    """Cross-domain analogy: cosine similarity of feature vectors.

    Context: ``source`` and ``target`` vectors.
    """
    u = [float(x) for x in ctx.get("source", [1.0, 0.0, 1.0])]
    v = [float(x) for x in ctx.get("target", [1.0, 1.0, 0.0])]
    c = max(0.0, cosine_similarity(u, v))
    signals = {"structural_similarity": round(c, 6)}
    return DomainResult(
        domain="analogy", signals=signals, confidence=c,
        score_signals=["structural_similarity"],
        evidence=["cosine of relational feature vectors"],
        primitive_trace=["cosine_similarity"],
    )


# ── domain registry ───────────────────────────────────────────────────────

DOMAIN_REGISTRY: Dict[str, Domain] = {
    "faraid": Domain(
        "faraid", "core", ["exact_share"], _op_faraid,
        "Quran 4:11-12 (awl/radd/asaba); qf_core/fiqh/faraid.py", "RULE"),
    "zakat": Domain(
        "zakat", "core", ["gini"], _op_zakat,
        "Quran 9:103; 2.5% rate; qf_core/fiqh/zakat.py", "RULE"),
    "qiraat": Domain(
        "qiraat", "core", ["dependable_fraction"], _op_qiraat,
        "Mutawatir qiraat isnad; BFT f=(n-1)/3; qf_core/verify/qiraat_bft.py",
        "VERIFY"),
    "claim_provenance": Domain(
        "claim_provenance", "engines", ["confidence_product"],
        _op_claim_provenance,
        "products/claim_provenance/engine.py (path-product DAG)", "ENGINE"),
    "reasoning_audit": Domain(
        "reasoning_audit", "engines", ["confidence_product"],
        _op_reasoning_audit,
        "products/reasoning_audit/engine.py (chain-product)", "ENGINE"),
    "ihsan_topology": Domain(
        "ihsan_topology", "science", ["euler_characteristic"],
        _op_ihsan_topology,
        "research/science/mizan_cosmic_balance_homology (chi, balance)", "MODEL"),
    "dhikr_coherence": Domain(
        "dhikr_coherence", "science", ["kuramoto_order_parameter"],
        _op_dhikr_coherence,
        "research/science/dhikr_oscillatory_coherence (Kuramoto r)", "MODEL"),
    "interpretation": Domain(
        "interpretation", "engines", ["shannon_entropy"], _op_interpretation,
        "products/interpretation_scanner (reading entropy)", "ENGINE"),
    "analogy": Domain(
        "analogy", "engines", ["cosine_similarity"], _op_analogy,
        "products/analogy_engine (structural vector cosine)", "ENGINE"),
}


def all_domains() -> Dict[str, Domain]:
    """Return the full domain registry."""
    return dict(DOMAIN_REGISTRY)


def domains_for_layer(layer: str) -> Dict[str, Domain]:
    """Return the domains belonging to a base-space layer."""
    return {n: d for n, d in DOMAIN_REGISTRY.items() if d.layer == layer}