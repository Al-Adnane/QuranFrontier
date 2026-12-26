"""WARRANT-M: a status algebra and proof-composition checker for mathematical lemmas.

A lemma warrant is

    L = <S, A, D, P, K, C>

statement, axiom pack, definitions/domains, proof, trusted kernel, computation
certificates. Every artifact carries EXACTLY ONE status from `Status`, and the status of
a composed theorem is the join (weakest link) of its dependency closure -- with the rule
that numerical evidence can never be upgraded by composition.

This module implements the lattice and the seven composition checks. It deliberately
does NOT implement proof checking: that is the job of the kernel named in `Lemma.kernel`.
What it checks is the *composition law* -- that a set of already-statused lemmas really
composes into the theorem being claimed, and if not, which exact condition failed.

Statuses are ordered, weakest first, so that `join = min`:

    OPEN < HEURISTIC < NUMERICAL_EVIDENCE_ONLY
         < CONDITIONAL_ON_NAMED_HYPOTHESES < VERIFIED_COMPUTATION < KERNEL_VERIFIED

`VERIFIED_COMPUTATION` sits below `KERNEL_VERIFIED` because an exact computation outside
the kernel is not a proof term; `CONDITIONAL...` sits below it because an unproved named
hypothesis is weaker than an exact computation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple


class Status(IntEnum):
    """The warrant status lattice. Higher rank = stronger claim."""

    OPEN = 0
    HEURISTIC = 1
    NUMERICAL_EVIDENCE_ONLY = 2
    CONDITIONAL_ON_NAMED_HYPOTHESES = 3
    VERIFIED_COMPUTATION = 4
    KERNEL_VERIFIED = 5

    @classmethod
    def join(cls, statuses: Iterable["Status"]) -> "Status":
        """Weakest link. Empty set is KERNEL_VERIFIED (no dependency to weaken)."""
        statuses = list(statuses)
        return min(statuses) if statuses else cls.KERNEL_VERIFIED


#: Statuses that require an actual proof term (not only a computation).
_NEEDS_PROOF = {Status.CONDITIONAL_ON_NAMED_HYPOTHESES, Status.KERNEL_VERIFIED}


@dataclass(frozen=True)
class Lemma:
    """One lemma warrant. `domains` are declared tags (e.g. 'Real', 'Measure', 'Finite')."""

    id: str
    statement: str
    status: Status
    axiom_pack: frozenset = frozenset({"ZFC"})
    domains: frozenset = frozenset()
    deps: Tuple[str, ...] = ()
    proof: Optional[str] = None            # None == MISSING
    kernel: Optional[str] = None           # e.g. 'lean4-4.x+mathlib'
    computation: Optional[str] = None      # certificate id, kept apart from proof
    uses_native_decide: bool = False       # kernel trusts the compiled evaluator

    def is_missing_proof(self) -> bool:
        return self.proof is None and self.status in _NEEDS_PROOF


@dataclass
class GapCertificate:
    """Why a composition failed. Mirrors the field names in the WARRANT-M spec."""

    target: str
    missing_lemmas: List[str] = field(default_factory=list)
    unmatched_domains: List[str] = field(default_factory=list)
    extra_axioms_required: List[str] = field(default_factory=list)
    unverified_computations: List[str] = field(default_factory=list)
    circular_dependencies: List[str] = field(default_factory=list)
    missing_proofs: List[str] = field(default_factory=list)
    downgraded_by: List[str] = field(default_factory=list)

    def is_empty(self) -> bool:
        return not (self.missing_lemmas or self.unmatched_domains
                    or self.extra_axioms_required or self.unverified_computations
                    or self.circular_dependencies or self.missing_proofs)

    def to_dict(self, status: Status) -> Dict[str, object]:
        return {
            "target": self.target,
            "missing_lemmas": self.missing_lemmas,
            "unmatched_domains": self.unmatched_domains,
            "extra_axioms_required": self.extra_axioms_required,
            "unverified_computations": self.unverified_computations,
            "circular_dependencies": self.circular_dependencies,
            "missing_proofs": self.missing_proofs,
            "downgraded_by": self.downgraded_by,
            "status": status.name,
        }


@dataclass
class Composition:
    status: Status
    gaps: GapCertificate

    def ok(self) -> bool:
        return self.gaps.is_empty() and self.status >= Status.CONDITIONAL_ON_NAMED_HYPOTHESES


def _topological(lemmas: Dict[str, Lemma]) -> Tuple[List[str], List[str]]:
    """Kahn's algorithm. Returns (order, cyclic ids)."""
    indeg = {k: 0 for k in lemmas}
    for k, l in lemmas.items():
        for d in l.deps:
            if d in indeg:
                indeg[k] += 1
    queue = sorted(k for k, v in indeg.items() if v == 0)
    order = []
    while queue:
        k = queue.pop(0)
        order.append(k)
        for other, l in lemmas.items():
            if k in l.deps:
                indeg[other] -= 1
                if indeg[other] == 0:
                    queue.append(other)
    cyclic = sorted(set(lemmas) - set(order))
    return order, cyclic


def compose(target: str, deps: Sequence[str], lemmas: Dict[str, Lemma], *,
            target_axioms: Optional[Set[str]] = None,
            environment_domains: Optional[Set[str]] = None,
            target_status: Optional[Status] = None) -> Composition:
    """Check the seven composition conditions for `target` built from `deps`.

    `target_axioms` / `environment_domains` are what the target's own formal environment
    admits. Anything a dependency needs beyond that is a gap, never silently imported.
    """
    gap = GapCertificate(target=target)
    closure: Dict[str, Lemma] = {}

    # 1. every dependency exists (transitively)
    stack = list(deps)
    while stack:
        k = stack.pop()
        if k not in lemmas:
            gap.missing_lemmas.append(k)
            continue
        if k in closure:
            continue
        closure[k] = lemmas[k]
        stack.extend(lemmas[k].deps)

    order, cyclic = _topological(closure) if closure else ([], [])
    gap.circular_dependencies = cyclic

    # 2. domain matching: each lemma's declared domains must be admitted by the target
    if environment_domains is not None:
        for k in sorted(closure):
            extra = set(closure[k].domains) - set(environment_domains)
            gap.unmatched_domains.extend(f"{k}:{d}" for d in sorted(extra))

    # 3. axiom packs: a dependency may not silently add axioms
    if target_axioms is not None:
        for k in sorted(closure):
            extra = set(closure[k].axiom_pack) - set(target_axioms)
            gap.extra_axioms_required.extend(f"{k}:{a}" for a in sorted(extra))

    # 4. proofs and computation certificates
    for k in sorted(closure):
        l = closure[k]
        if l.is_missing_proof():
            gap.missing_proofs.append(k)
        if l.status >= Status.VERIFIED_COMPUTATION and l.computation is None \
                and not l.uses_native_decide and l.proof is None:
            gap.unverified_computations.append(k)

    # 5. the join, plus the no-promotion rule
    joined = Status.join(closure[k].status for k in order) if order else Status.OPEN
    if any(closure[k].uses_native_decide for k in closure):
        if joined > Status.VERIFIED_COMPUTATION:
            joined = Status.VERIFIED_COMPUTATION
            gap.downgraded_by.append("native_decide: kernel trusts the compiled evaluator")
    for k in sorted(closure):
        if closure[k].status <= Status.NUMERICAL_EVIDENCE_ONLY:
            if joined > Status.NUMERICAL_EVIDENCE_ONLY:
                joined = Status.NUMERICAL_EVIDENCE_ONLY
            gap.downgraded_by.append(f"{k}: numerical evidence cannot be promoted")

    if gap.missing_lemmas or gap.circular_dependencies or gap.missing_proofs:
        joined = Status.OPEN
    elif gap.unmatched_domains or gap.extra_axioms_required or gap.unverified_computations:
        joined = Status.join([joined, Status.CONDITIONAL_ON_NAMED_HYPOTHESES])

    # a target may not claim more than it composes to
    if target_status is not None and joined > target_status:
        joined = target_status
        gap.downgraded_by.append(
            f"target claimed at most {target_status.name}; composition gives weaker")

    return Composition(status=joined, gaps=gap)
