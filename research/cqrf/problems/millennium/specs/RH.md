# RH — Riemann hypothesis

## Statement

Every non-trivial zero of the Riemann zeta function has real part 1/2.

## Status

`CLAIMED_UNVERIFIED` — Alpöge announced a Lean proof on 2026-11-20; the independent replay
reports its source build, axiom audit and fresh-kernel check as pending, and no
verification receipt exists. Nothing in this repository treats RH as proved.

## Status basis

Alpöge announced a Lean proof on 2026-11-20; the independent replay
(rohanarun/alpoge-rh-replay) reports its source build, axiom audit and fresh-kernel check
as pending. No verification receipt exists.

## Formalisation

`formalStatement: null`. Core Lean 4.34.1 has no ℂ and no Riemann zeta function; writing a
proxy and calling it "RH" is the autoformalisation failure documented in arXiv:2610.08144
for the Navier–Stokes claim, and is refused rather than approximated.

## Domain map

`research/cqrf/problems/number_theory/` — 15 nodes, 15 edges (head `RH`, with `GRH`,
`MERTENS`, `LINDELÖF`, `DBN`, `PNT`; `BSD`, `GOLDBACH`, `TWIN` share methods).

## Probes

`research/cqrf/data/problem_RH.json` — four probes (`zeta_identities`, `zeros`, `mertens`,
`prime_counting`). They check proved identities and finite tables of zeros and prime
counts; none is evidence about the hypothesis.

## Receipts

`research/cqrf/data/problem_RH.json` — digest `c273862301e921ca…`. Check with
`python3.14 -m research.cqrf.problems.number_theory.rh --check`.
The 2026-11-20 announcement has **no** verification receipt in this repository; its replay
status is recorded in the ledger, not turned into a proof.

## What would count as a solution

- A proof that every non-trivial zero of ζ(s) has real part 1/2 (the stated form), with a
  verification receipt: source build, axiom audit against the allowed set, fresh-kernel
  check.
- For the 2026-11-20 announcement: the pending independent replay completing those checks.

## Open items

- No formal statement (needs ℂ and ζ in Lean).
- No verification receipt for the announcement; status stays `CLAIMED_UNVERIFIED`.
- **Replay progress (rohanarun/alpoge-rh-replay)**: 109,719/175,187 modules of the original release have recorded module evidence; the short grh-lean edition builds at Lean v4.35.0 with only `propext`, `Classical.choice`, `Quot.sound` (0 `sorry`); full Main end-to-end checks are still pending.
- The number-theory folder also carries the other number-theory ledger problems; RH is its
  head.
