"""School granularity: two-level quotient (riwāya fine, madhhab coarse).

Fibers are equivalence classes of jurists sharing an uṣūl core. The
quotient groups fibers by that core; the riwāya level is never erased
(quotient entries carry their members). Granularity is a verdict with
a reason, not UNKNOWN-by-default:
  TOO_FINE   every fiber is its own class (madhhab categories erased)
  TOO_COARSE distinct uṣūl cores merged (precision lost) — detectable
             only against a declared expected core count
  BALANCED   otherwise
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional, Tuple

from research.cqrf.qmath.errors import SpecViolation


class GranularityVerdict(Enum):
    BALANCED = "balanced"
    TOO_FINE = "too_fine"
    TOO_COARSE = "too_coarse"


@dataclass(frozen=True)
class Fiber:
    fiber_id: str
    usul_core: Tuple[str, ...]
    riwayat: Tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.usul_core:
            raise SpecViolation("fiber needs a non-empty usul core")


class SchoolSpace:
    def __init__(self) -> None:
        self._fibers: Dict[str, Fiber] = {}

    def add(self, fiber: Fiber) -> None:
        if fiber.fiber_id in self._fibers:
            raise SpecViolation(f"duplicate fiber {fiber.fiber_id!r}")
        self._fibers[fiber.fiber_id] = fiber

    def quotient(self) -> Dict[Tuple[str, ...], Tuple[str, ...]]:
        out: Dict[str, list] = {}
        for fid, f in self._fibers.items():
            out.setdefault(f.usul_core, []).append(fid)
        return {k: tuple(sorted(v)) for k, v in sorted(out.items())}

    def verdict(self, expected_cores: Optional[int] = None) -> GranularityVerdict:
        if not self._fibers:
            raise SpecViolation("empty school space")
        q = self.quotient()
        if len(q) == len(self._fibers) and len(self._fibers) > 1:
            return GranularityVerdict.TOO_FINE
        if expected_cores is not None and len(q) < expected_cores:
            return GranularityVerdict.TOO_COARSE
        return GranularityVerdict.BALANCED
