"""ARS confluence, honestly scoped. This replaces the export's unsound
Knaster-Tarski claim (monotonicity proof inverted; see QURANMATH_IDEAS_NOTE).

Theorem implemented here (finite, static scopes): if every rule's scope
and admissibility are independent of the current state, every maximal
saturation sequence reaches the same normal form:
    remaining = universe \\ union(scopes of admitted rules)
No fixed-point machinery is needed; saturation terminates because the
applied set grows monotonically in a finite rule set.

Counterexample implemented here (state-dependent admission): rule u is
admitted only while v has not been applied. Order v,u leaves u's scope
unremoved; order u,v removes it. Two normal forms — confluence FAILS.
The engine therefore refuses a confluence claim for state-dependent
rules and exhibits the counterexample instead.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import permutations
from typing import Callable, FrozenSet, List, Optional, Sequence, Tuple

from research.cqrf.qmath.errors import SpecViolation


@dataclass(frozen=True)
class StaticRule:
    name: str
    scope: FrozenSet[int]


@dataclass(frozen=True)
class DynamicRule:
    name: str
    scope: FrozenSet[int]
    admitted_when: Callable[[FrozenSet[str]], bool]  # depends on applied set


def _valid_names(rules: Sequence) -> List[str]:
    names = [r.name for r in rules]
    if len(set(names)) != len(names):
        raise SpecViolation(f"duplicate rule names: {names}")
    return names


def saturate_static(rules: Sequence[StaticRule], universe: FrozenSet[int],
                    order: Sequence[str]) -> FrozenSet[int]:
    by_name = {r.name: r for r in rules}
    remaining = set(universe)
    for name in order:
        remaining -= set(by_name[name].scope)
    return frozenset(remaining)


def saturate_dynamic(rules: Sequence[DynamicRule], universe: FrozenSet[int],
                     order: Sequence[str]) -> FrozenSet[int]:
    by_name = {r.name: r for r in rules}
    applied: set = set()
    remaining = set(universe)
    for name in order:
        r = by_name[name]
        if r.admitted_when(frozenset(applied)):
            remaining -= set(r.scope)
            applied.add(name)
    return frozenset(remaining)


def normal_forms_static(rules: Sequence[StaticRule],
                        universe: FrozenSet[int]) -> set:
    names = _valid_names(rules)
    if len(names) > 7:
        raise SpecViolation("exhaustive permutation check limited to 7 rules")
    return {saturate_static(rules, universe, p) for p in permutations(names)}


def normal_forms_dynamic(rules: Sequence[DynamicRule],
                         universe: FrozenSet[int]) -> set:
    names = _valid_names(rules)
    if len(names) > 7:
        raise SpecViolation("exhaustive permutation check limited to 7 rules")
    return {saturate_dynamic(rules, universe, p) for p in permutations(names)}


def confluence_status_static(rules: Sequence[StaticRule],
                             universe: FrozenSet[int]) -> Tuple[bool, set]:
    nfs = normal_forms_static(rules, universe)
    expected = frozenset(universe - set().union(*[set(r.scope) for r in rules])
                         if rules else set(universe))
    return (len(nfs) == 1 and nfs == {expected}), nfs


def state_dependent_counterexample() -> Tuple[List[DynamicRule], FrozenSet[int], set]:
    """v always admitted (removes 3); u admitted only if v not yet applied
    (removes 2). Order u,v -> remaining {1}; order v,u -> remaining {1,2}."""
    rules = [
        DynamicRule("u", frozenset({2}), lambda applied: "v" not in applied),
        DynamicRule("v", frozenset({3}), lambda applied: True),
    ]
    universe = frozenset({1, 2, 3})
    return rules, universe, normal_forms_dynamic(rules, universe)


def claim_confluence(rules: Sequence, universe: FrozenSet[int]) -> str:
    """The only honest entry point: static rules get a theorem, dynamic
    rules get a refusal with the counterexample exhibited."""
    if rules and all(isinstance(r, StaticRule) for r in rules):
        ok, _ = confluence_status_static(rules, universe)  # type: ignore[arg-type]
        return "STATIC_CONFLUENT" if ok else "STATIC_CHECK_FAILED"
    if rules and all(isinstance(r, DynamicRule) for r in rules):
        nfs = normal_forms_dynamic(rules, universe)  # type: ignore[arg-type]
        if len(nfs) > 1:
            return f"STATE_DEPENDENT_NOT_CONFLUENT: {len(nfs)} normal forms {sorted(map(sorted, nfs))}"
        return "STATE_DEPENDENT_CONFLUENT_ON_THIS_FIXTURE_ONLY"
    raise SpecViolation("mixed or empty rule set: declare one regime")


if __name__ == "__main__":
    srules = [StaticRule("a", frozenset({1, 2})), StaticRule("b", frozenset({2, 3}))]
    print("static:", claim_confluence(srules, frozenset({1, 2, 3, 4})))
    rules, universe, nfs = state_dependent_counterexample()
    print("dynamic:", claim_confluence(rules, universe), "normal forms:", sorted(map(sorted, nfs)))
