"""𝒦: theories indexed by reading and sources, proofs, minimal cores, symmetries."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from itertools import combinations
from typing import Any, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Tuple

from .errors import QMathError, SpecViolation
from .formula import Signature, Z3Context, check, rename, symbols
from .records import Basis, Claim


class Verdict(Enum):
    PROVED = "proved"
    REFUTED = "refuted"
    OPEN = "open"
    UNKNOWN = "unknown"


class Inconsistent(QMathError):
    """The chosen sources contradict each other. Everything would follow, so nothing is proved."""


@dataclass(frozen=True)
class Result:
    verdict: Verdict
    cores: Tuple[FrozenSet[str], ...] = ()      # every minimal core, smallest first


Theory = Mapping[str, Any]                      # claim id -> formula


def theory(claims: Iterable[Claim], reading: str, sources: Iterable[str]) -> Dict[str, Any]:
    """Th(r, S). Only claims enter; an utterance is a different type and cannot."""
    S, out = set(sources), {}
    for c in claims:
        if not isinstance(c, Claim):
            raise SpecViolation("only claims enter a theory")
        if reading in c.readings and (c.basis is Basis.ASSUMPTION or c.source in S):
            out[c.id] = c.formula
    return out


class Prover:
    def __init__(self, sig: Signature, timeout_ms: int = 4000):
        self.sig, self.ctx, self.timeout = sig, Z3Context(sig), timeout_ms

    def sat(self, fs: Iterable[Any]) -> Optional[bool]:
        z3 = self.ctx.z3
        s = z3.Solver()
        s.set("timeout", self.timeout)
        for f in fs:
            check(f, self.sig)
            s.add(self.ctx.tr(f))
        r = s.check()
        return True if r == z3.sat else False if r == z3.unsat else None

    def entails(self, th: Theory, goal: Any, only: Optional[Iterable[str]] = None) -> Optional[bool]:
        keys = th.keys() if only is None else only
        r = self.sat([th[k] for k in keys] + [["~", goal]])
        return None if r is None else not r

    def _shrink(self, th: Theory, goal: Any, keep: Iterable[str]) -> FrozenSet[str]:
        core = list(keep)
        for k in list(core):
            rest = [x for x in core if x != k]
            if self.entails(th, goal, rest):
                core = rest
        return frozenset(core)

    def cores(self, th: Theory, goal: Any) -> Tuple[FrozenSet[str], ...]:
        """All minimal sets of claims that prove the goal (Reiter's hitting-set tree)."""
        found: set = set()
        seen: set = set()
        stack = [frozenset(th)]
        while stack:
            avail = stack.pop()
            if avail in seen:
                continue
            seen.add(avail)
            core = next((c for c in found if c <= avail), None)
            if core is None:
                if not self.entails(th, goal, avail):
                    continue
                core = self._shrink(th, goal, sorted(avail))
                found.add(core)
            stack.extend(avail - {k} for k in core)
        return tuple(sorted(found, key=lambda c: (len(c), sorted(c))))

    def prove(self, th: Theory, goal: Any) -> Result:
        check(goal, self.sig)
        ok = self.sat(th.values())
        if ok is False:
            raise Inconsistent(", ".join(sorted(self.conflict(th))))
        if ok is None:
            return Result(Verdict.UNKNOWN)
        yes = self.entails(th, goal)
        if yes:
            return Result(Verdict.PROVED, self.cores(th, goal))
        no = self.entails(th, ["~", goal])
        if no:
            return Result(Verdict.REFUTED, self.cores(th, ["~", goal]))
        return Result(Verdict.UNKNOWN if yes is None or no is None else Verdict.OPEN)

    def conflict(self, th: Theory) -> FrozenSet[str]:
        """A minimal set of claims that cannot all hold."""
        core = sorted(th)
        for k in list(core):
            rest = [x for x in core if x != k]
            if self.sat(th[x] for x in rest) is False:
                core = rest
        return frozenset(core)

    def redundant(self, th: Theory) -> List[str]:
        """Claims already entailed by the others."""
        return [k for k in th if self.entails(th, th[k], [x for x in th if x != k])]

    # -- distinguishability ------------------------------------------------

    def _invariant(self, th: Theory, m: Mapping[str, str]) -> bool:
        """The renaming leaves the theory equivalent to itself. A permutation of finite
        order need only be checked in one direction."""
        touched = [f for f in th.values() if symbols(f, self.sig) & m.keys()]
        return all(self.entails(th, rename(f, m)) for f in touched)

    def symmetries(self, th: Theory) -> List[Tuple[Tuple[str, str], ...]]:
        """Swaps, and pairs of disjoint swaps, that preserve the theory. Longer
        permutations are not searched, so the list is a lower bound on Aut(Th)."""
        used = set().union(*(symbols(f, self.sig) for f in th.values())) if th else set()
        kind = lambda x: self.sig.consts.get(x) or self.sig.preds[x]
        swaps = [(a, b) for a, b in combinations(sorted(used), 2) if kind(a) == kind(b)]
        single = [(s,) for s in swaps if self._invariant(th, _swap(s))]
        done = {s[0] for s in single}
        double = [(s, t) for s, t in combinations([x for x in swaps if x not in done], 2)
                  if not set(s) & set(t) and self._invariant(th, {**_swap(s), **_swap(t)})]
        return single + double

    def orbits(self, th: Theory) -> List[Tuple[str, ...]]:
        """Groups of symbols that the found symmetries map onto one another."""
        parent: Dict[str, str] = {}

        def root(x: str) -> str:
            parent.setdefault(x, x)
            while parent[x] != x:
                x = parent[x]
            return x
        for sym in self.symmetries(th):
            for a, b in sym:
                parent[root(a)] = root(b)
        groups: Dict[str, List[str]] = {}
        for x in list(parent):
            groups.setdefault(root(x), []).append(x)
        return sorted(tuple(sorted(g)) for g in groups.values() if len(g) > 1)


def _swap(p: Sequence[str]) -> Dict[str, str]:
    return {p[0]: p[1], p[1]: p[0]}
