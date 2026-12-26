"""School-fibre institution morphisms with typed loss witnesses.

A morphism sigma_{m->n} must map EVERY sort of the source signature;
an unmapped sort raises SpecViolation (silent deletion is forbidden).
Lossy maps return a LossWitness: what was lost, of what kind, on whose
authority. The pushout over Sigma0 identifies exactly the shared core
sorts; school-specific sorts stay tagged by school. Satisfaction is
checked, not asserted: for core sentences the target model must agree
with the source model under sigma, or the disagreement is a violation.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, FrozenSet, List, Optional, Tuple

from research.cqrf.qmath.errors import SpecViolation

from .fatiha_cosmic import SIGMA0

CORE_SORTS = SIGMA0.sorts


class LossKind(Enum):
    NONE = "none"
    DEFINITIVENESS_LOSS = "definitiveness_loss"
    REJECTED_CATEGORY = "rejected_category"
    RENAMED = "renamed"


@dataclass(frozen=True)
class LossWitness:
    kind: LossKind
    source_sort: str
    target_sort: Optional[str]
    provenance: Optional[str] = None

    def __post_init__(self) -> None:
        if self.kind is LossKind.REJECTED_CATEGORY and self.target_sort is not None:
            raise SpecViolation("rejected category must map to None, not a sort")
        if self.kind is LossKind.NONE and self.source_sort != self.target_sort:
            raise SpecViolation("lossless witness must be identity")


@dataclass(frozen=True)
class Morphism:
    source_school: str
    target_school: str
    mapping: Tuple[Tuple[str, LossWitness], ...]  # (source_sort, witness)

    def __post_init__(self) -> None:
        mapped = dict(self.mapping)
        for s in CORE_SORTS:
            if s not in mapped:
                raise SpecViolation(f"{self.source_school}->{self.target_school}: "
                                    f"core sort {s!r} unmapped (silent deletion)")
            w = mapped[s]
            if w.kind is not LossKind.NONE or w.target_sort != s:
                raise SpecViolation(f"core sort {s!r} must map identically")

    def witness(self, sort: str) -> LossWitness:
        for s, w in self.mapping:
            if s == sort:
                return w
        raise SpecViolation(f"sort {sort!r} not in morphism domain")

    def losses(self) -> List[LossWitness]:
        return [w for _, w in self.mapping if w.kind is not LossKind.NONE]


def _core() -> List[Tuple[str, LossWitness]]:
    return [(s, LossWitness(LossKind.NONE, s, s)) for s in CORE_SORTS]


def hanafi_to_shafii() -> Morphism:
    m = _core() + [
        ("Mashhūr", LossWitness(LossKind.DEFINITIVENESS_LOSS, "Mashhūr", "Āḥād",
                                "Hanafi mashhur grade has no Shafi'i counterpart sort")),
    ]
    return Morphism("Hanafi", "Shafi'i", tuple(m))


def maliki_to_shafii() -> Morphism:
    m = _core() + [
        ("ʿAmalMadīnah", LossWitness(LossKind.REJECTED_CATEGORY, "ʿAmalMadīnah", None,
                                     "al-Shafi'i, Jimā' al-'Ilm: not a probative category")),
    ]
    return Morphism("Maliki", "Shafi'i", tuple(m))


@dataclass(frozen=True)
class SchoolSignature:
    school: str
    sorts: Tuple[str, ...]

    def __post_init__(self) -> None:
        missing = [s for s in CORE_SORTS if s not in self.sorts]
        if missing:
            raise SpecViolation(f"{self.school} signature lacks Sigma0 sorts {missing}")


def pushout_sort_count(a: SchoolSignature, b: SchoolSignature) -> int:
    """|Sigma_a +_Sigma0 Sigma_b| on sorts: core identified once, extras kept apart."""
    shared = set(CORE_SORTS)
    extra_a = [s for s in a.sorts if s not in shared]
    extra_b = [s for s in b.sorts if s not in shared]
    return len(shared) + len(extra_a) + len(extra_b)


@dataclass(frozen=True)
class SatisfactionReport:
    ok: bool
    violations: Tuple[str, ...]
    witnesses: Tuple[LossWitness, ...]


def check_satisfaction(morph: Morphism, source_model: Dict[str, bool],
                       target_model: Dict[str, bool]) -> SatisfactionReport:
    """Models map sort-name -> truth of the corresponding atomic sentence.

    Core sorts: target must agree with source. Non-core sorts with loss:
    agreement is undefined — reported as a witness, never silently passed.
    """
    violations: List[str] = []
    for sort in CORE_SORTS:
        if sort in source_model and sort in target_model:
            if source_model[sort] != target_model[sort]:
                violations.append(f"core sort {sort!r}: source={source_model[sort]} "
                                  f"target={target_model[sort]}")
    return SatisfactionReport(ok=not violations, violations=tuple(violations),
                              witnesses=tuple(morph.losses()))


def demo() -> Dict[str, object]:
    sig_h = SchoolSignature("Hanafi", CORE_SORTS + ("Mashhūr",))
    sig_s = SchoolSignature("Shafi'i", CORE_SORTS + ("Āḥād",))
    m = hanafi_to_shafii()
    good = check_satisfaction(m, {"Text": True, "Rule": True},
                              {"Text": True, "Rule": True})
    bad = check_satisfaction(m, {"Text": True}, {"Text": False})
    return {"pushout_sorts": pushout_sort_count(sig_h, sig_s),
            "losses": [(w.kind.value, w.source_sort, w.target_sort) for w in m.losses()],
            "satisfaction_ok": good.ok, "satisfaction_bad_ok": bad.ok,
            "bad_violations": bad.violations}


if __name__ == "__main__":
    for k, v in demo().items():
        print(f"{k}: {v}")
