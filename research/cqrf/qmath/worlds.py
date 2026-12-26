"""Small finite worlds: a concrete case in which given formulas all hold.

A world is what shows, in Lean, that sources agree with each other, or that something does not
follow from them. Z3 only proposes the world; Lean checks every formula in it."""
from __future__ import annotations

import hashlib
import itertools
import json
from collections import Counter
from typing import Any, Dict, FrozenSet, Iterator, List, Optional, Set, Tuple

from .errors import QMathError
from .formula import Signature, symbols, to_lean
from .kernel import question
from .lean import Theorem

LARGEST = 9             # members over all sorts together
_World = Tuple[Dict[str, int], Dict[str, int], Set[Tuple[str, Tuple[int, ...]]]]


def _sorts(f: Any) -> Set[str]:
    if f[0] in ("all", "ex"):
        return {s for _, s in f[1]} | _sorts(f[2])
    return set().union(*(_sorts(x) for x in f[1:] if isinstance(x, (list, tuple))))


def _sizes(sorts: List[str]) -> Iterator[Dict[str, int]]:
    """Every choice of sizes, smallest total first."""
    for total in range(len(sorts), LARGEST + 1):
        for t in itertools.product(range(1, total + 1), repeat=len(sorts)):
            if sum(t) == total:
                yield dict(zip(sorts, t))


def _translator(size: Dict[str, int], at: Dict[Tuple[str, int], Any],
                facts: Dict[Tuple[str, Tuple[int, ...]], Any], sig: Signature) -> Any:
    """A formula as Z3 booleans over a world of the given sizes."""
    import z3

    def tr(f: Any, env: Dict[str, int]) -> Any:
        op, a = f[0], f[1:]
        if op in ("all", "ex"):
            cases = [tr(a[1], {**env, **{v: i for (v, _), i in zip(a[0], t)}})
                     for t in itertools.product(*(range(size[x]) for _, x in a[0]))]
            return z3.And(cases) if op == "all" else z3.Or(cases)
        if op == "->":
            return z3.Implies(tr(a[0], env), tr(a[1], env))
        if op == "<->":
            return tr(a[0], env) == tr(a[1], env)
        if op in ("&", "|"):
            return (z3.And if op == "&" else z3.Or)([tr(x, env) for x in a])
        if op == "~":
            return z3.Not(tr(a[0], env))
        ways = [[(env[x], None)] if x in env else [(i, at[x, i]) for i in range(size[sig.consts[x]])] for x in a]
        out = []
        for w in itertools.product(*ways):
            v = tuple(i for i, _ in w)
            fact = (z3.BoolVal((v[0] == v[1]) == (op == "=")) if op in ("=", "!=")
                    else facts.setdefault((op, v), z3.Bool(f"{op}{v}")))
            out.append(z3.And(*[c for _, c in w if c is not None], fact))
        return z3.Or(out)

    return tr


def _name_one(s: Any, at: Dict[Tuple[str, int], Any], c: str, size: Dict[str, int], sig: Signature) -> None:
    """A constant is exactly one member of its sort."""
    import z3
    for i in range(size[sig.consts[c]]):
        at[c, i] = z3.Bool(f"{c}={i}")
    s.add(z3.PbEq([(at[c, i], 1) for i in range(size[sig.consts[c]])], 1))


def _read(m: Any, size: Dict[str, int], at: Dict[Tuple[str, int], Any],
          facts: Dict[Tuple[str, Tuple[int, ...]], Any]) -> _World:
    import z3
    true = lambda b: z3.is_true(m.eval(b, model_completion=True))
    return size, {c: i for (c, i), b in at.items() if true(b)}, {k for k, b in facts.items() if true(b)}


def _search(fs: List[Any], size: Dict[str, int], used: FrozenSet[str], sig: Signature) -> Optional[_World]:
    import z3
    facts: Dict[Tuple[str, Tuple[int, ...]], Any] = {}
    at: Dict[Tuple[str, int], Any] = {}
    s = z3.Solver()
    s.set("timeout", 20000)
    for c in (c for c in sig.consts if c in used):
        _name_one(s, at, c, size, sig)
    tr = _translator(size, at, facts, sig)
    for f in fs:
        s.add(tr(f, {}))
    r = s.check()
    if r == z3.unknown:
        raise QMathError("the search for a small world ran out of time")
    if r == z3.unsat:
        return None
    return _read(s.model(), size, at, facts)


def find(fs: List[Any], sig: Signature) -> _World:
    used = frozenset().union(*(symbols(f, sig) for f in fs))
    need = set().union(*(_sorts(f) for f in fs), (sig.consts[c] for c in sig.consts if c in used),
                       *(sig.preds[p] for p in sig.preds if p in used))
    for size in _sizes([s for s in sig.sorts if s in need]):
        w = _search(fs, size, used, sig)
        if w:
            return w
    raise QMathError(f"no world with at most {LARGEST} members was found for {len(fs)} formulas")


def world(fs: List[Any], sig: Signature) -> Theorem:
    """∃ sorts, relations and members such that every formula holds."""
    return _theorem(fs, find(fs, sig), sig)


def _theorem(fs: List[Any], found: _World, sig: Signature) -> Theorem:
    size, consts, facts = found
    used = frozenset().union(*(symbols(f, sig) for f in fs))
    ps = [p for p in sig.preds if p in used]
    rel = lambda p: " → ".join([*sig.preds[p], "Prop"])
    statement = (f" :\n    ∃ ({' '.join(size)} : Type)"
                 + "".join(f" ({p} : {rel(p)})" for p in ps)
                 + "".join(f" ({c} : {sig.consts[c]})" for c in consts)
                 + ",\n      " + " ∧\n      ".join(to_lean(f, sig, False) for f in fs))
    key = hashlib.sha256(statement.encode()).hexdigest()[:12]
    name, ns = f"world_{key}", f"W_{key}"
    d = [f"abbrev {s} := Fin {n}" for s, n in size.items()]
    d += [f"abbrev {c} : {sig.consts[c]} := {i}" for c, i in consts.items()]
    for p in ps:
        xs = [f"x{i}" for i in range(len(sig.preds[p]))]
        rows = ["(" + " && ".join(f"{x} == {i}" for x, i in zip(xs, v)) + ")" for q, v in sorted(facts) if q == p]
        args = " ".join(f"({x} : {s})" for x, s in zip(xs, sig.preds[p])) if rows else \
            " ".join(f"(_ : {s})" for s in sig.preds[p])
        d.append(f"abbrev {p} {args} : Prop := ({' || '.join(rows) or 'false'}) = true")
    goals = f"refine ⟨{', '.join(['?_'] * len(fs))}⟩ <;> decide" if len(fs) > 1 else "decide"
    proof = f"⟨{', '.join(f'{ns}.{x}' for x in [*size, *ps, *consts])}, by {goals}⟩"
    return Theorem(name, statement, proof, question(fs), True, f"namespace {ns}\n" + "\n".join(d) + f"\nend {ns}\n")


MEMBERS = 3             # members of each sort in a shared world
LARGER = (4, 6)         # tried when a set does not fit in a world of that size
HOLDS = 300             # formulas in a shared world, so that Lean reads it quickly
TRIED = 12              # shared worlds offered to a set before a new one is opened
WORK = 40_000_000       # Z3 resource units for one offer: unlike a clock, the same on every machine


class _Shared:
    """One world being filled with every set of formulas that fits in it."""

    def __init__(self, sig: Signature, members: int = MEMBERS) -> None:
        import z3
        self.sig = sig
        self.size = {x: members for x in sig.sorts}
        self.at: Dict[Tuple[str, int], Any] = {}
        self.facts: Dict[Tuple[str, Tuple[int, ...]], Any] = {}
        self.named: Set[str] = set()
        self.holds: Dict[str, Any] = {}
        self.model: Any = None
        self.solver = z3.Solver()
        self.solver.set("rlimit", WORK)
        self.tr = _translator(self.size, self.at, self.facts, sig)

    def take(self, new: Dict[str, Any]) -> bool:
        """Add the formulas if all that the world already holds stays true with them."""
        import z3
        for c in self.sig.consts:
            if c not in self.named and any(c in symbols(f, self.sig) for f in new.values()):
                _name_one(self.solver, self.at, c, self.size, self.sig)
                self.named.add(c)
        self.solver.push()
        for f in new.values():
            self.solver.add(self.tr(f, {}))
        if self.solver.check() != z3.sat:
            self.solver.pop()
            return False
        self.model = self.solver.model()
        self.holds.update(new)
        return True

    def theorem(self) -> Theorem:
        size, consts, facts = _read(self.model, self.size, self.at, self.facts)
        fs = list(self.holds.values())
        used = frozenset().union(*(symbols(f, self.sig) for f in fs))
        need = set().union(*(_sorts(f) for f in fs), (self.sig.consts[c] for c in self.sig.consts if c in used),
                           *(self.sig.preds[p] for p in self.sig.preds if p in used))
        size = {x: n for x, n in size.items() if x in need}
        return _theorem(fs, (size, {c: i for c, i in consts.items() if c in used},
                             {(p, v) for p, v in facts if p in used}), self.sig)


def cover(sets: List[List[Any]], sig: Signature) -> List[Theorem]:
    """Few worlds such that each set of formulas holds, whole, in one of them."""
    done: List[_Shared] = []
    alone: List[Theorem] = []
    where: Dict[str, List[int]] = {}
    # largest first, so that a set inside an earlier one is found already covered
    for fs in sorted(sets, key=lambda fs: (-len(fs), sorted(map(json.dumps, fs)))):
        keys = {json.dumps(f): f for f in fs}
        near = Counter(i for k in keys for i in where.get(k, ()))
        if any(n == len(keys) for n in near.values()):
            continue
        order = [i for i, _ in near.most_common(TRIED // 2)]
        order += [i for i in range(len(done) - 1, -1, -1) if i not in order][:TRIED - len(order)]
        for i in order:
            new = {k: f for k, f in keys.items() if k not in done[i].holds}
            if len(done[i].holds) + len(new) <= HOLDS and done[i].take(new):
                break
        else:
            i, new = len(done), keys
            for members in (MEMBERS, *LARGER):
                w = _Shared(sig, members)
                if w.take(new):
                    done.append(w)
                    break
            else:
                alone.append(world(fs, sig))    # it needs other sizes than a shared world has
                continue
        for k in new:
            where.setdefault(k, []).append(i)
    return [w.theorem() for w in done] + alone
