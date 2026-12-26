"""Silence atlas with strict precedence and terminal statuses.

Two defects in the export's Gate 4 are fixed here:
  1. Precedence ambiguity: FLAG and UNMODELED are existential while
     unanimous POS/NEG are universal; evaluated in the wrong order a
     single FLAG cell is swallowed by an all-POS match. Here the order
     is fixed: FLAG > UNMODELED > CrossDisputed > unanimous > SILENT.
  2. SILENT collapsing to mubāḥ: deontic_default() returns None for
     SILENT. Silence is epistemic non-derivation, never permissibility.
Every atlas outcome is a terminal status (TERMINAL_STATUSES); the module
is additive and not wired into fatiha_model.build().
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet, List, Optional, Sequence, Set

from research.cqrf.qmath.errors import SpecViolation


class Local(Enum):
    POS = "POS"
    NEG = "NEG"
    INTRA_DISPUTED = "INTRA_DISPUTED"
    SILENT = "SILENT"
    UNMODELED = "UNMODELED"
    FLAG = "FLAG"


# Deontic opposition (Opp), not Boolean negation.
OPP_PAIRS = {frozenset({"Wajib(a)", "Haram(a)"}), frozenset({"Mandub(a)", "Makruh(a)"})}


def opposite(literal: str) -> Optional[str]:
    for pair in OPP_PAIRS:
        if literal in pair:
            other = next(iter(pair - {literal}))
            # generalise the action token: Wajib(a) -> Haram(a)
            return other
    return None


def evaluate_cell(extensions: Sequence[FrozenSet[str]], phi: str,
                  unmodeled_support: bool = False) -> Local:
    """extensions: admissible extension sets (each a set of literals).
    Empty extension set at this point -> FLAG. Unmodeled support -> UNMODELED
    (blocks SILENT). Opposition uses Opp, not negation."""
    if not extensions:
        return Local.FLAG
    if unmodeled_support:
        return Local.UNMODELED
    opp = opposite(phi)
    has_phi = any(phi in e for e in extensions)
    has_opp = opp is not None and any(opp in e for e in extensions)
    all_phi = all(phi in e for e in extensions)
    all_opp = opp is not None and all(opp in e for e in extensions)
    if has_phi and has_opp:
        return Local.INTRA_DISPUTED
    if all_phi:
        return Local.POS
    if all_opp:
        return Local.NEG
    return Local.SILENT


class AtlasOutcome(Enum):
    FLAGGED_INCOHERENT = "Flagged-Incoherent"
    UNMODELED_INCOMPLETE = "Unmodeled-Incomplete"
    CROSS_DISPUTED = "Cross-Disputed"
    AGREED_POSITIVE = "Model-Agreed-Positive"
    AGREED_NEGATIVE = "Model-Agreed-Negative"
    MODEL_SILENT = "Model-Silent"


TERMINAL_STATUSES: FrozenSet[AtlasOutcome] = frozenset(AtlasOutcome)


def aggregate(atlas: Sequence[Local]) -> AtlasOutcome:
    """Strict precedence: FLAG, UNMODELED, cross-dispute, unanimous, silent."""
    cells: Set[Local] = set(atlas)
    if Local.FLAG in cells:
        return AtlasOutcome.FLAGGED_INCOHERENT
    if Local.UNMODELED in cells:
        return AtlasOutcome.UNMODELED_INCOMPLETE
    if Local.POS in cells and Local.NEG in cells:
        return AtlasOutcome.CROSS_DISPUTED
    if cells == {Local.POS}:
        return AtlasOutcome.AGREED_POSITIVE
    if cells == {Local.NEG}:
        return AtlasOutcome.AGREED_NEGATIVE
    if cells <= {Local.SILENT, Local.INTRA_DISPUTED}:
        return AtlasOutcome.MODEL_SILENT
    # POS/NEG mixed with SILENT only: no unanimity, no dispute.
    return AtlasOutcome.MODEL_SILENT


def deontic_default(outcome: AtlasOutcome) -> Optional[str]:
    """SILENT never defaults to Mubah. Only unanimous outcomes carry a
    deontic reading, and even then the caller must name the school."""
    if outcome is AtlasOutcome.AGREED_POSITIVE:
        return "POS(where established)"
    if outcome is AtlasOutcome.AGREED_NEGATIVE:
        return "NEG(where established)"
    return None


@dataclass(frozen=True)
class AtlasReport:
    outcome: AtlasOutcome
    cells: int
    deontic_default: Optional[str]

    def __post_init__(self) -> None:
        if self.outcome not in TERMINAL_STATUSES:
            raise SpecViolation("atlas outcome is not a terminal status")


def atlas_for(phi: str, cell_verdicts: Sequence[Local]) -> AtlasReport:
    if not cell_verdicts:
        raise SpecViolation("empty atlas: no cells evaluated")
    out = aggregate(cell_verdicts)
    return AtlasReport(out, len(cell_verdicts), deontic_default(out))
