"""Formal predicates, KB, ikhtilaf, bridge, critic."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from pydantic import BaseModel, Field

from .constitution import (
    EpistemicLevel,
    Modality,
    Scope,
    Tier,
    ClaimStatus,
    OmegaResidual,
    tier_of,
    FORBIDDEN_KEYS,
)
from research.cqrf.core.guardrails import (canonical_key, FORBIDDEN_EQUALITY_CLAIMS,
                                    COMPACT_FORBIDDEN)
from .ontology import ClassicalOntology


class Predicate(BaseModel):
    name: str
    args: List[str]
    negated: bool = False
    modality: Modality = Modality.PROBABLE
    scope: Scope = Scope.CONTEXTUAL
    level: EpistemicLevel
    tier: Tier
    source_id: str = "unknown"

    def key(self) -> Tuple[str, frozenset]:
        return (self.name, frozenset(a.lower() for a in self.args))

    def canonical(self) -> str:
        sign = "NOT " if self.negated else ""
        return f"{sign}{self.name}({', '.join(self.args)}) [{self.modality.value}/{self.scope.value}]"


class KB:
    def __init__(self) -> None:
        self.preds: List[Predicate] = []

    def add(self, p: Predicate) -> None:
        self.preds.append(p)

    def extend(self, ps: Iterable[Predicate]) -> None:
        self.preds.extend(ps)

    def primary(self) -> List[Predicate]:
        return [p for p in self.preds if p.tier in (Tier.DIVINE, Tier.TRANSMITTED, Tier.METHODOLOGY)]

    def auxiliary(self) -> List[Predicate]:
        return [p for p in self.preds if p.tier == Tier.AUXILIARY]


class Evidence(BaseModel):
    level: EpistemicLevel
    tier: Tier
    payload: Dict[str, Any] = Field(default_factory=dict)
    predicates: List[Predicate] = Field(default_factory=list)
    omega: Optional[OmegaResidual] = None
    source_id: str
    provenance: str
    scholar: Optional[str] = None


@dataclass
class IkhtilafBranch:
    scholar: str
    position: str
    source: str
    predicates: List[Predicate]

    def fingerprint(self) -> str:
        return f"{self.scholar}:{'|'.join(p.canonical() for p in self.predicates)}"


class IkhtilafSet:
    def __init__(self) -> None:
        self.branches: List[IkhtilafBranch] = []

    def add(self, branch: IkhtilafBranch) -> None:
        if all(b.fingerprint() != branch.fingerprint() for b in self.branches):
            self.branches.append(branch)

    def is_ikhtilaf(self) -> bool:
        return len(self.branches) > 1

    def positions(self) -> List[str]:
        return sorted({b.position for b in self.branches})


class BridgeRejection(Exception):
    pass


class NeuroSymbolicBridge:
    """Maps continuous features to ontology labels only — no free theology."""

    def __init__(self, ontology: ClassicalOntology, confidence_gate: float = 0.85) -> None:
        self.ontology = ontology
        self.gate = confidence_gate

    def translate_metric_only(self, level: EpistemicLevel) -> Predicate:
        """Safe default: metrics/topology emit observation labels, not themes."""
        name = "LETTER_METRIC" if level == EpistemicLevel.L4_METRICS else "INDEX_LABEL"
        if not self.ontology.has(name):
            name = "INDEX_LABEL"
        return Predicate(
            name=name,
            args=["observation"],
            modality=Modality.PROBABLE,
            scope=Scope.CONTEXTUAL,
            level=level,
            tier=Tier.AUXILIARY,
            source_id=f"L{level.value}_bridge",
        )

    def translate_structural_hypothesis(
        self, level: EpistemicLevel, confidence: float
    ) -> Optional[Predicate]:
        if confidence < self.gate:
            raise BridgeRejection(f"confidence {confidence} < gate {self.gate}")
        if not self.ontology.has("RING_COMPOSITION"):
            raise BridgeRejection("RING_COMPOSITION missing from ontology")
        return Predicate(
            name="RING_COMPOSITION",
            args=["hypothesis"],
            modality=Modality.PROBABLE,
            scope=Scope.CONTEXTUAL,
            level=level,
            tier=Tier.AUXILIARY,
            source_id=f"L{level.value}_tda",
        )


@dataclass
class CriticVerdict:
    status: ClaimStatus
    reason: str
    readings: List[str] = field(default_factory=list)


class EpistemicCritic:
    """Deterministic critic enforcing A1–A7."""

    def evaluate(
        self,
        kb: KB,
        ikhtilaf: IkhtilafSet,
        omega: OmegaResidual,
    ) -> CriticVerdict:
        if omega.mutashabih_detected:
            return CriticVerdict(
                ClaimStatus.OMEGA_BOUNDARY,
                "Mutashabih / formalization boundary: knowledge consigned; computation does not adjudicate.",
            )

        if ikhtilaf.is_ikhtilaf():
            return CriticVerdict(
                ClaimStatus.IKHTILAF_DETECTED,
                "Multiple classical readings preserved. System does not adjudicate (A3).",
                readings=ikhtilaf.positions(),
            )

        primary = kb.primary()
        auxiliary = kb.auxiliary()

        if auxiliary and not primary:
            return CriticVerdict(
                ClaimStatus.EPISTEMIC_SILENCE,
                "Auxiliary patterns without L1–L3 grounding (A4).",
            )

        for aux in auxiliary:
            if not self._grounded(aux, primary):
                return CriticVerdict(
                    ClaimStatus.EPISTEMIC_SILENCE,
                    f"Auxiliary {aux.canonical()} lacks primary grounding.",
                )

        for aux in auxiliary:
            for prim in primary:
                if aux.key() == prim.key() and aux.negated != prim.negated:
                    if prim.modality == Modality.ABSOLUTE and aux.modality == Modality.PROBABLE:
                        return CriticVerdict(
                            ClaimStatus.REJECTED,
                            f"Primary {prim.canonical()} overrides auxiliary {aux.canonical()}.",
                        )

        return CriticVerdict(
            ClaimStatus.VALIDATED,
            "Conforms to constitution: primary present; auxiliaries descriptive. NOT a ruling.",
        )

    @staticmethod
    def _grounded(aux: Predicate, primary: List[Predicate]) -> bool:
        if not primary:
            return False
        # Metrics are grounded if any primary textual/exegetical node exists
        if aux.name in ("LETTER_METRIC", "ABJAD_METRIC", "INDEX_LABEL", "RING_COMPOSITION"):
            return any(p.tier in (Tier.DIVINE, Tier.TRANSMITTED, Tier.METHODOLOGY) for p in primary)
        for p in primary:
            if p.name == aux.name:
                return True
            if set(a.lower() for a in p.args) & set(a.lower() for a in aux.args):
                return True
        return False


def scan_forbidden(payload: Dict[str, Any]) -> None:
    def walk(o: Any) -> None:
        if isinstance(o, dict):
            for k, v in o.items():
                ck = canonical_key(k)
                if (ck in FORBIDDEN_KEYS or ck in FORBIDDEN_EQUALITY_CLAIMS
                        or ck.replace("_", "") in COMPACT_FORBIDDEN):
                    raise ValueError(f"Forbidden key: {k}")
                walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(payload)
