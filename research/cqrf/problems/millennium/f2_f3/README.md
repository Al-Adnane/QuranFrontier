# F2/F3 development workspace (initialized 2026-12-27)

Status: specification/initialization only; BSD remains OPEN. This workspace is for the
next stage after the direct-descent audit is locked. It contains contracts and status,
not new proofs beyond the existing scoped artifacts.

## Modules

- `f2/` — local Kummer annihilators. Target: exact F3 linear algebra on
  H^1(Q_v,E[phi]) and dual H^1(Q_v,E'[phat]) with the nondegenerate local Tate pairing
  and zero float thresholds. Current status: partial E5 span-basis certificate;
  standard dot product is not the local pairing in current coordinates; p=3 ramified
  filtration and basis conversion remain open.
- `f3/` — scoped Lean 4 formalization. Target: E5 descent exact sequence and ternary
  plane cubic torsor check. Current status: bare Lean 4 arithmetic certificate compiles;
  full Galois cohomology/descent/torsor formalization remains a Mathlib-dependent project.

## Allowed claims

Only `Sha(E)[phi]=0`, `Sha(E)[3]=0`, direct dimension/excess statements, and
machine-bounded conditional conclusions. Never claim `Sha(E)[3^inf]=0`, finiteness of
Sha, `#Sha=1`, Weak BSD, Strong BSD, or BSD from finite computations.

## Dependency order

1. Direct-descent audit ledger locked: 3,827/3,827 direct matches, zero discrepancies,
   three-hash provenance per curve.
2. F2: local pairing basis conversion and exact annihilator certificates, starting with
   E5 p=2,3,7,19.
3. F3: scoped Lean 4 exact-sequence formalization and ternary-cubic torsor check for E5.

Existing working artifacts remain in the evidence area; this directory is the new
development root for F2/F3 code and specifications.
