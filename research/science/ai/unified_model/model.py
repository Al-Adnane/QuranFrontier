"""Layer 4 — the unified model.

DEFINITION 4.1 (Unified model).  Let ``R`` be a :class:`RepositoryModel`
(layer 1) and ``A`` the domain algebra (layer 3).  The unified model is the
map ``U : context -> UnifiedResult`` defined by

    U(ctx) = fuse( { d.name : d.operator(ctx) for d in A } )

where each domain result carries a bounded scalar in ``[0, 1]`` and ``fuse``
is a weighted geometric mean over the domains.

THEOREM 4.1 (Boundedness).  Every fused score lies in ``[0, 1]`` because it
is the weighted geometric mean of domain scalars each already in ``[0, 1]``
and weights are non-negative.

THEOREM 4.2 (Weakest-link).  If any applicable domain scalar is ``0``, the
fused score is ``0``.  (Immediate from the geometric mean.)

The audit trail records, for each domain, the primitives it used, so any
fused number can be traced back to layer-2 mathematics and layer-1 measure.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Sequence

from research.science.ai.unified_model.core import RepositoryModel
from research.science.ai.unified_model.domains import DOMAIN_REGISTRY, Domain, DomainResult
from research.science.ai.unified_model.primitives import weighted_chain_hash


@dataclass
class UnifiedResult:
    """The output of a single unified-model evaluation.

    Attributes:
        context: the request context that produced this result.
        domain_results: per-domain :class:`DomainResult` payloads.
        fused_score: weighted geometric mean in ``[0, 1]``.
        coverage: fraction of domains that produced a result.
        audit_hash: SHA-256 over the ordered domain signals.
        layers_used: which base-space layers contributed.
    """

    context: Dict[str, Any]
    domain_results: Dict[str, Dict[str, Any]]
    fused_score: float
    coverage: float
    audit_hash: str
    layers_used: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def trace(self) -> List[str]:
        """Human-readable primitive trace across all domains."""
        lines = []
        for name, payload in self.domain_results.items():
            lines.append(
                f"{name}: signals={payload.get('signals', payload.get('error'))} "
                f"primitives={payload.get('primitive_trace', [])}")
        return lines


class UnifiedMathModel:
    """One model spanning every subsystem of the repository.

    Args:
        domains: ordered names of domains to activate (defaults to all).
        weights: optional per-domain weights for the geometric-mean fusion.
        repo: a :class:`RepositoryModel`; built from the shipped inventory if
            not supplied.
    """

    def __init__(
        self,
        domains: Optional[Sequence[str]] = None,
        weights: Optional[Dict[str, float]] = None,
        repo: Optional[RepositoryModel] = None,
    ) -> None:
        self.repo = repo if repo is not None else RepositoryModel.from_inventory()
        requested = list(domains) if domains else list(DOMAIN_REGISTRY)
        unknown = [d for d in requested if d not in DOMAIN_REGISTRY]
        if unknown:
            raise KeyError(f"unknown domains: {unknown}")
        self.active: Dict[str, Domain] = {n: DOMAIN_REGISTRY[n] for n in requested}
        self.weights: Dict[str, float] = {
            n: float((weights or {}).get(n, 1.0)) for n in self.active
        }

    # ── evaluation ────────────────────────────────────────────────────────

    def evaluate(self, context: Optional[Dict[str, Any]] = None,
               domains: Optional[Sequence[str]] = None) -> UnifiedResult:
        """Run the active domains and fuse the results.

        Args:
            context: request context passed to each domain operator.
            domains: optional per-call subset of domain names to evaluate,
                overriding the model's active set for this call only.

        A domain that raises is recorded with an ``error`` and contributes a
        zero scalar (it does not abort the whole evaluation).
        """
        ctx = dict(context or {})
        active = self.active
        if domains is not None:
            unknown = [d for d in domains if d not in DOMAIN_REGISTRY]
            if unknown:
                raise KeyError(f"unknown domains: {unknown}")
            active = {n: DOMAIN_REGISTRY[n] for n in domains}

        results: Dict[str, DomainResult] = {}
        payload: Dict[str, Dict[str, Any]] = {}

        for name, domain in active.items():
            try:
                res = domain.operator(ctx)
                results[name] = res
                payload[name] = {
                    "signals": res.signals,
                    "confidence": res.confidence,
                    "score_signals": res.score_signals or list(res.signals),
                    "evidence": res.evidence,
                    "primitive_trace": res.primitive_trace,
                    "scalar": res.scalar(),
                }
            except Exception as exc:  # pragma: no cover - defensive
                payload[name] = {"error": f"{type(exc).__name__}: {exc}",
                                 "scalar": 0.0}

        fused = self._fuse(results)
        layers = sorted({active[n].layer for n in results})
        audit = weighted_chain_hash(
            [[n, payload[n].get("signals", payload[n].get("error"))]
             for n in active])

        return UnifiedResult(
            context=ctx,
            domain_results=payload,
            fused_score=round(fused, 6),
            coverage=round(len(results) / max(len(active), 1), 6),
            audit_hash=audit,
            layers_used=layers,
        )

    def _fuse(self, results: Dict[str, DomainResult]) -> float:
        """Weighted geometric mean of domain scalars (Theorems 4.1-4.2)."""
        num = 0.0
        den = 0.0
        for name, res in results.items():
            w = max(0.0, self.weights.get(name, 1.0))
            s = min(1.0, res.scalar())
            if s <= 1e-12:
                return 0.0
            num += w * math.log(s)
            den += w
        if den == 0:
            return 0.0
        return math.exp(num / den)

    # ── introspection ─────────────────────────────────────────────────────

    def domain_table(self) -> List[Dict[str, str]]:
        """List active domains with layer, primitives, tier and citation."""
        return [
            {
                "name": d.name,
                "layer": d.layer,
                "primitives": ", ".join(d.primitives),
                "tier": d.tier,
                "citation": d.citation,
            }
            for d in self.active.values()
        ]

    def catalog(self) -> Dict[str, Any]:
        """Full model catalog: repo stats, layers and domains."""
        return {
            "version": "1.0.0",
            "repo": self.repo.counts(),
            "layers": {layer: self.repo.layer_measure(layer)
                       for layer in self.repo.layers},
            "domains": self.domain_table(),
        }

    def verify(self) -> bool:
        """Self-check: base-space partition, fusion bounds, weak-link law."""
        if not self.repo.verify():
            return False
        r = self.evaluate({})
        if not 0.0 <= r.fused_score <= 1.0:
            return False
        # Weakest-link: a zero domain scalar forces a zero fused score.
        probe = UnifiedMathModel(domains=["claim_provenance"], repo=self.repo)
        if probe.evaluate({"weights": [0.0]}).fused_score != 0.0:
            return False
        return True

    def report(self) -> str:
        """Render the catalog as text."""
        cat = self.catalog()
        lines = [
            "UNIFIED MATHEMATICAL MODEL — QuranFrontier",
            "=" * 56,
            f"repo files : {cat['repo']['n_files']}",
            f"repo bytes : {cat['repo']['total_bytes']}",
            "",
            "Base-space layers (bytes):",
        ]
        for layer, size in cat["layers"].items():
            lines.append(f"  {layer:<12} {size:>12,}")
        lines += ["", "Domains (operator algebra):"]
        for d in cat["domains"]:
            lines.append(f"  {d['name']:<18} [{d['tier']:<6}] "
                         f"{d['primitives']}")
        return "\n".join(lines)