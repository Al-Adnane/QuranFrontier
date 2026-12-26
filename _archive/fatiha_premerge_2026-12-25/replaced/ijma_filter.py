"""Ijmāʿ as filter, not output: E_adm = {E : forall phi in Ijmāʿ_verified, E does not derive ¬phi}.

The verified-consensus set is an INPUT (cited rulings), never computed here.
An extension that derives the negation of a verified-consensus literal is
removed, with the breached locus recorded. If the filter empties the set,
the result is a typed FLAG (EmptyAdmissibility), distinct from silence.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import FrozenSet, List, Mapping, Optional, Sequence, Tuple

from research.cqrf.qmath.errors import SpecViolation


def neg(literal: str) -> str:
    return literal[1:] if literal.startswith("¬") else "¬" + literal


@dataclass(frozen=True)
class FilterResult:
    kept: Tuple[FrozenSet[str], ...]
    dropped: Tuple[Tuple[FrozenSet[str], str], ...]  # (extension, breached locus)
    empty_admissibility: bool


def filter_extensions(extensions: Sequence[FrozenSet[str]],
                      verified_consensus: FrozenSet[str],
                      provenance: Optional[Mapping[str, str]] = None) -> FilterResult:
    """provenance: consensus literal -> citation anchor. Every consensus
    literal used must carry one; an uncited 'consensus' is a SpecViolation."""
    if verified_consensus and provenance is None:
        raise SpecViolation("verified consensus requires a provenance mapping")
    if provenance is not None:
        missing = [phi for phi in verified_consensus if not provenance.get(phi)]
        if missing:
            raise SpecViolation(f"verified-consensus literals without citation: {missing}")
    kept: List[FrozenSet[str]] = []
    dropped: List[Tuple[FrozenSet[str], str]] = []
    for ext in extensions:
        breached = next((phi for phi in sorted(verified_consensus) if neg(phi) in ext), None)
        if breached is None:
            kept.append(ext)
        else:
            dropped.append((ext, breached))
    return FilterResult(tuple(kept), tuple(dropped), empty_admissibility=not kept and bool(extensions))
