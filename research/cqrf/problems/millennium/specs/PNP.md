# PNP — P versus NP

## Statement

P = NP or P ≠ NP for decision problems on a Turing machine.

## Status

`OPEN` — Clay lists the problem as unsolved. Nothing in this repository upgrades it.

## Status basis

Clay lists it unsolved.

## Formalisation

`formalStatement: null`. Core Lean 4.34.1 has no Turing machines, no complexity classes
and no asymptotics over languages; a proxy statement would be the autoformalisation error
of arXiv:2610.08144. No formal statement is entered.

## Domain map

`research/cqrf/problems/complexity/` — 12 nodes, 14 edges (head `PNP`).

## Probes

`research/cqrf/data/problem_PNP.json` — six probes:

| Probe | What it checks |
|---|---|
| `sat_vs_bruteforce` | DPLL agrees with exhaustive search on random 3-CNF (40/40) |
| `cook_levin` | 3-SAT → CLIQUE preserves satisfiability (15/15) |
| `gi_certificates` | a permutation witness is accepted, a corrupted one rejected (10/10 each) |
| `shor_reduction` | classical order-finding factors small semiprimes (8/8) |
| `proof_strategy_dispute` | barrier theorems as admitted undercutters: no proof-strategy node survives the grounded extension |
| `ars_confluence` | 0/72 static 3-element rule systems non-confluent; the state-dependent counterexample gives 2 normal forms |

Attack #1 (`SOLVE_ATTEMPT.md`, `attack.py`) closes the framework's two proposed links as a
route: the admission/defeat graph is theorem bookkeeping, and ARS saturation has no
resource bound. None of the probes is evidence for either side.

## Receipts

`research/cqrf/data/problem_PNP.json` — digest `e6669970352739a3762bcc66578f968e3db05a8a4c162a719f422e5f62851e19`.
Check with `python3.14 -m research.cqrf.problems.complexity.pnp --check`.

## What would count as a solution

- **P = NP**: one explicit polynomial-time algorithm for SAT (or any NP-complete problem).
- **P ≠ NP**: a language in NP with no polynomial-time decider — equivalently a
  super-polynomial SAT lower bound, or (Cook–Reckhow) no polynomially bounded proof
  system for tautologies.
- Any such proof must evade the three barriers recorded in the map: relativization
  (Baker–Gill–Solovay 1975), natural proofs (Razborov–Rudich 1997), algebrization
  (Aaronson–Wigderson 2008).

## Open items

- No formal statement (needs a Turing-machine model and a class hierarchy in Lean).
- No proof; the finite probes cannot witness either side (the statement quantifies over
  all languages and all polynomials).
- The only candidate theorem programmes (non-natural circuit lower bounds, proof
  complexity, fine-grained/structural consequences) are open themselves and none is
  implemented here.
