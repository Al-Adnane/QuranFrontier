# BSD — Birch and Swinnerton-Dyer

## Statement

The order of vanishing of L(E, s) at s = 1 equals the Mordell–Weil rank of E.

## Status

`OPEN` — Clay lists the problem as unsolved. Nothing in this repository upgrades it.

## Status basis

Clay lists it unsolved.

## Formalisation

`formalStatement: null`. Core Lean 4.34.1 has no elliptic curves, no L-functions and no
Mordell–Weil theorem; a proxy would be the autoformalisation error of arXiv:2610.08144.
No formal statement is entered.

## Domain map

`research/cqrf/problems/number_theory/` — 15 nodes, 15 edges; `BSD` is a node of the
number-theory map with one edge: `BSD → RH` `shares_methods` (both are statements about
L-functions and their zeros).

## Probes

`research/cqrf/data/problem_BSD.json` — four probes (`hasse_weil`, `birch_product`,
`torsion_mazur`, `integral_points`). They verify proved ingredients (Hasse–Weil point
counts on small curves, the Birch–Swinnerton-Dyer product against computed ranks on small
curves, Mazur's torsion classification range, integral-point tables); none bears on the
conjecture.

## Receipts

`research/cqrf/data/problem_BSD.json` — digest `f34bac262362…`. Check with
`python3.14 -m research.cqrf.problems.number_theory.bsd --check`.

## What would count as a solution

- A proof of the stated equality for every elliptic curve over ℚ (analytic rank equals
  algebraic rank), or a counterexample (a curve where the order of vanishing differs from
  the rank).
- Known partial results (rank ≤ 1, analytic rank 0 and 1) are not the statement.

## Open items

- No formal statement.
- No proof; the probes verify ingredients only.
