# Ledger axioms: Q1, Q2/Q6, Q12, Q22, Q33 corrections (2026-12-27)

Date: 2026-12-27
Status: DRAFT SPECIFICATION — not executed, no claims made.
Track: T (theory ledger).
Scope: formal corrections to the BSD proof-program ledger (`specs/BSD_PROOF_PROGRAM.md`)
and the obligation grid (`evidence/bsd_obligation_grid.json`). BSD remains OPEN.
This file states axioms only; it does not prove anything and does not upgrade any status.

## Q1 — Sha[p^∞] infinitude criterion

**Axiom Q1.** For an elliptic curve E/Q and a prime p:

```
Sha(E)[p^∞] is infinite  ⟺  corank_{Z_p} Sel_{p^∞}(E) > rank E(Q).
```

**Justification.** The p-primary part Sha(E)[p^∞] is infinite iff it contains a non-trivial
divisible subgroup (Q_p/Z_p)^d with d > 0. By the Selmer exact sequence
0 → E(Q) ⊗ Q_p/Z_p → Sel_{p^∞}(E) → Sha(E)[p^∞] → 0, such a divisible subgroup exists
iff the p-corank of Sel_{p^∞}(E) strictly exceeds the Mordell–Weil rank.

**Ledger effect:** Any claim "Sha[3] is infinite" at rank ≥ 2 must exhibit corank_{Z_3}
Sel_{3^∞}(E) > rank. No current cell makes this claim; the cell remains OPEN.

## Q2/Q6 — CM curves at analytic rank 2

**Axiom Q2/Q6.** Sha(E) finiteness is OPEN for CM elliptic curves of analytic rank r_an ≥ 2.

**Justification.** Rubin's theorem (Rubin 1991) covers p-parts of BSD for CM curves at
analytic rank r_an ≤ 1 (and rank 0 in the original Coates–Wiles result). No theorem extends
Rubin's result to analytic rank ≥ 2 for CM curves. The grid cell `general.sha_finite_ge2`
correctly lists rank ≥ 2 Sha finiteness as OPEN.

**Ledger effect:** No cell may claim Sha finiteness proved for CM curves at rank ≥ 2.
Any such claim is retracted to OPEN.

## Q12 — Selmer squeeze at rank change

**Axiom Q12.** If rank E(Q) increases from r = 2 to r = 3 while dim_F3 Sel_3(E) = 3,
then dim_F3 Sha(E)[3] = 0.

**Justification.** The exact sequence
0 → E(Q)/3E(Q) → Sel_3(E) → Sha(E)[3] → 0
gives dim Sha[3] ≤ dim Sel_3 - dim E/3E = dim Sel_3 - (r + dim E[3]).
With dim E[3] = 1 (rational 3-torsion present) and r = 3: dim Sha[3] ≤ 3 - 4 = -1,
which is impossible; hence dim Sha[3] = 0 and dim Sel_3 must be at least 4 if rank = 3.
Equivalently: if dim Sel_3 = 3 and rank = 3 with full rational 3-torsion, the data are
inconsistent; one of the two inputs is wrong.

**Ledger effect:** For E5 (rank 2, dim Sel_3 = 3): dim Sha[3] ≤ 3 - 3 = 0, consistent with
Sha[3] = 0. For any rank-3 curve with dim Sel_3 = 3: the inputs are inconsistent; the cell
must be re-examined. No current cell claims rank 3 with dim Sel_3 = 3.

## Q22 — Euler-system obstruction at rank ≥ 2

**Axiom Q22.** The Kolyvagin Euler-system argument fails at analytic rank r_an ≥ 2 because
Heegner points vanish or are torsion: L'(E, 1) = 0 when r_an ≥ 2.

**Justification.** The Gross–Zagier formula relates L'(E, 1) to the Néron–Tate height of a
Heegner point. When r_an ≥ 2, L'(E, 1) = 0, so the Heegner point has height 0 (hence is
torsion) and cannot generate a non-trivial Euler system. The obstruction is geometric/analytic
(height vanishing), not a failure of local prime conditions (anomalous primes).

**Ledger effect:** The grid cell `general.rank_eq_an_ge2` (OPEN) correctly attributes the
blocker to "no general analogue of Gross–Zagier/Kolyvagin." No cell may claim rank equality
at rank ≥ 2 via Euler systems.

## Q33 — Sha[p] is unconditionally finite

**Axiom Q33.** For every elliptic curve E/Q and every prime p, Sha(E)[p] is finite.

**Justification.** Sha(E)[p] embeds as a subgroup of Sel_p(E), which is finite (it is an
F_p-vector space of finite dimension computed by descent). Therefore Sha(E)[p] is finite
unconditionally — no finiteness hypothesis on Sha is needed.

**Ledger effect:** This is a structural fact, not a computation. Any cell discussing
"Sha(E)[3] finite" as an assumption (as the current cycle-1 cells do) may note Q33:
Sha(E)[3] is finite unconditionally; what is open is whether dim Sha(E)[3] = 0 at rank ≥ 2.

## Summary of ledger state after corrections

| Cell | Before | After |
|---|---|---|
| `general.sha_finite_ge2` | OPEN | OPEN (unchanged; Q2/Q6 confirms CM rank ≥ 2 also OPEN) |
| `general.rank_eq_an_ge2` | OPEN | OPEN (unchanged; Q22 confirms Euler obstruction at r_an ≥ 2) |
| cycle-1 `sha_3` cells | UNMODELED | UNMODELED (unchanged; Q33 notes Sha[3] finite unconditionally but dim = 0 open) |
| `curveE5.sha_3` | CONDITIONAL | CONDITIONAL (unchanged; Q12 shows dim Sel_3 = 3 with rank 2 ⇒ Sha[3] = 0 is consistent but still conditional on local completeness) |
