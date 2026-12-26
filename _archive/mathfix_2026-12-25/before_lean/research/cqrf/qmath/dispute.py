"""𝒟: disagreement as an attack graph with Dung's semantics. It lists positions and picks none."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import FrozenSet, Iterable, List, Set, Tuple

from .errors import SpecViolation

REBUT, UNDERCUT, UNDERMINE = "rebut", "undercut", "undermine"
ADMITTED, UNMODELED = "admitted", "unmodeled"
MAX_ARGS = 18


@dataclass(frozen=True)
class Attack:
    source: str
    target: str
    kind: str
    status: str = ADMITTED      # an attack whose rule no cited school admits is not applied
    reason: str = ""


class Graph:
    def __init__(self, args: Iterable[str], attacks: Iterable[Attack],
                 preferred_to: Iterable[Tuple[str, str]] = ()):
        self.args = tuple(sorted(set(args)))
        self.attacks = tuple(attacks)
        self.pref = frozenset(preferred_to)
        if len(self.args) > MAX_ARGS:
            raise SpecViolation(f"exact semantics is limited to {MAX_ARGS} arguments")
        for a in self.attacks:
            if a.source not in self.args or a.target not in self.args:
                raise SpecViolation(f"attack between unknown arguments: {a}")
            if a.kind not in (REBUT, UNDERCUT, UNDERMINE) or a.status not in (ADMITTED, UNMODELED):
                raise SpecViolation(f"unknown attack kind or status: {a}")
        if any((b, a) in self.pref for a, b in self.pref):
            raise SpecViolation("the preference is not strict")
        # A rebuttal fails only against a strictly preferred target. An undercut ignores preference.
        self.defeats: Set[Tuple[str, str]] = {
            (a.source, a.target) for a in self.attacks if a.status == ADMITTED
            and not (a.kind != UNDERCUT and (a.target, a.source) in self.pref)}

    @property
    def not_applied(self) -> List[Attack]:
        return [a for a in self.attacks if a.status == UNMODELED]

    def conflict_free(self, s: FrozenSet[str]) -> bool:
        return not any((a, b) in self.defeats for a in s for b in s)

    def defends(self, s: FrozenSet[str], x: str) -> bool:
        return all(any((d, a) in self.defeats for d in s)
                   for a in self.args if (a, x) in self.defeats)

    def admissible(self) -> List[FrozenSet[str]]:
        return [s for n in range(len(self.args) + 1) for s in map(frozenset, combinations(self.args, n))
                if self.conflict_free(s) and all(self.defends(s, x) for x in s)]

    def preferred(self) -> List[FrozenSet[str]]:
        adm = self.admissible()
        return sorted((s for s in adm if not any(s < t for t in adm)), key=sorted)

    def stable(self) -> List[FrozenSet[str]]:
        return [s for s in self.preferred()
                if all(x in s or any((a, x) in self.defeats for a in s) for x in self.args)]

    def grounded(self) -> FrozenSet[str]:
        s: FrozenSet[str] = frozenset()
        while True:
            t = frozenset(x for x in self.args if self.defends(s, x))
            if t == s:
                return s
            s = t
