# HODGE — Hodge conjecture

## Statement

Every Hodge class on a smooth projective variety over ℂ is a rational linear combination of classes of algebraic cycles.

## Status

`OPEN` — Clay lists the problem as unsolved. Nothing in this repository upgrades it.

## Status basis

Clay lists it unsolved.

## Formalisation

`formalStatement: null`. Core Lean 4.34.1 has no scheme theory, no cohomology and no ℂ as
needed here; a proxy statement would be the autoformalisation error of arXiv:2610.08144.
No formal statement is entered.

## Domain map

No dedicated folder. `algebraic geometry` is not in `open_problem_ledger.DOMAIN_FOLDERS`;
the id `HODGE` exists as one node of `research/cqrf/problems/mathematical_physics/domain.py`
(next to `YM`, `NS_REGULARITY`), reached by two `shares_methods` edges (`YM → HODGE`,
`DUY → HODGE`). Both edge notes say the link is methodological (harmonic analysis on
connections vs forms), not a proof link.

## Probes

None. No probe, no receipt: no finite test bears on a statement quantified over all smooth
projective varieties.

## Receipts

None. There is no `research/cqrf/data/problem_HODGE.json`.

## What would count as a solution

- A proof that every Hodge class on every smooth projective variety over ℂ is a rational
  linear combination of classes of algebraic cycles; or a counterexample (a variety and a
  Hodge class not so generated).
- Known partial cases (divisors, degree 1; certain varieties) are not the statement.

## Open items

- No domain folder and no typed map (the folder would start with a map from the statement's
  own objects: Hodge classes, algebraic cycles, cycle map, the known cases).
- No probes and no formal statement.
- Not a folder target until a domain map exists; recorded here so the seven are complete.
