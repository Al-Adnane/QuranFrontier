# Q4: Conditional residual vs. unruled-out Sha — Audit

**Verdict: NOT_COMPUTED for sharp bound; no overclaim made** — no finite-p audit was turned into Sha[odd]=0 or Sha[p^∞]=0, but no sharpest Cassels–Tate bound is given either.

## Grid state

| Cell | Status | Claim | Blocker |
|---|---|---|---|
| general.sha_finite_an_le1 | PROVED | Sha finite for analytic rank ≤ 1 | None |
| general.sha_finite_ge2 | OPEN | Sha finiteness in general is open | Theoretical boundary: no general finiteness proof for rank ≥ 2 |
| curve(N).sha_3 (E1-E4) | UNMODELED | Sha(E)[3] = 0 next dischargeable cell | No 3-descent (no 3-isogeny for these curves; Sage/Magma absent) |
| curveE5.sha_3 | CONDITIONAL | dim Sel^{φ̂}=1=dim E(Q)/φ̂E'(Q); dim Sel^φ=2=dim E'(Q)/φE(Q); dim Sel_3=3=dim E(Q)/3E(Q) | local-image-completeness lemma (hand-argued, finite sampling not standalone proof) |

## Sha[p] for p ≥ 5

**NOT AUDITED.** Search for "Sha[5]", "p >= 5", "prime-exclusion" across specs/ and evidence/ found nothing. No cell in the grid discusses Sha[5] or Sha[p≥5] for the cycle-1 or E5 curves.

## p^∞-divisible subgroup

Acknowledged in the Cassels–Tate pairing: IF Sha(E/Q)[3] is finite (OPEN at rank ≥ 2), then the alternating Cassels–Tate pairing forces dim_F3 Sha[3] EVEN and #Sha[3] a perfect square (Cassels 1962; Stein 2007; Poonen-Stoll; Stein-Watin). This is stated in the grid cell notes but is explicitly a constraint, not a discharge: the cell stays UNMODELED or CONDITIONAL.

## Bounded-residual ledger

**NOT PRESENT.** Search for "CONDITIONAL ON FINITENESS", "bounded-residual", "residual ledger" across the repo found nothing. No ledger entry with an explicit bound exists.

## What the audit leaves open

| Bound | Status |
|---|---|
| Sha[3] = 0 for E5 | CONDITIONAL on local completeness |
| Sha[3] for E1-E4 | UNMODELED (no 3-descent possible) |
| Sha[3] for 3,625 family curves | Machine-bounded via Cassels ratio |
| Sha[p≥5] | NOT AUDITED |
| Sha[3^∞] | OPEN (finiteness not established at rank ≥ 2) |
| Cassels–Tate square bound | Acknowledged but NOT COMPUTED as a bound |

## No overclaim

No file in the repo claims Sha[odd]=0, Sha[p^∞]=0, or unconditional rank-2 BSD. The grid correctly marks Sha finiteness at rank ≥ 2 as OPEN, and the E5 Sha_3 cell is CONDITIONAL with the blocking lemma explicitly named.

## Verdict

The sharpest Cassels–Tate square bound left after audited descents is: dim Sha[3] even IF finite (constraint only, not computed bound). Nothing is known about Sha[p≥5] or p^∞-divisible subgroups. No finite-p audit was turned into a global claim.
## Supersession note, 2026-12-27 (appended; earlier text unchanged)
Statements above that the Cassels-Tate pairing for r2_11_630 is "not computed", "unproven" or "NOT DONE" describe the state before the van Beek-Fisher implementation. The pairing has since been computed: see cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/RESULT.md (matrix alternating of rank 2, point classes in the kernel, non-zero on the classes 7 and 5, giving Sha(E)[3] = 0 and Sha(E')[3] = (Z/3)^2; 3-torsion only, BSD stays OPEN; one published example reproduced, the second not). The claim that the pairing is necessarily zero is refuted by that computation.
