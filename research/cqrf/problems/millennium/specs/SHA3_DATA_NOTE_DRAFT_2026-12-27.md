# DRAFT (not for circulation before external review)

# The 3-primary Tate–Shafarevich group of three elliptic curves of rank 2 and 3 with a rational 3-isogeny

## Abstract

For the elliptic curves 1862a1 (rank 2), 201042o1 and 308691b1 (rank 3), each with a rational point of order 3, we show by descent via the 3-isogeny φ : E → E/⟨T⟩ that Ш(E/Q)[3] = 0 and Ш(E′/Q)[3] = 0 for E and its isogenous curve E′. The local images are fixed by Schaefer's formula and realised by explicit p-adic points; the method is checked against five curves of rank 0 whose analytic Ш has order 9, where it detects Ш[3] ≅ (Z/3)² in every case. Nothing here bears on the finiteness of Ш or on the full Birch and Swinnerton-Dyer conjecture for these curves.

## 1. Curves

| Cremona | LMFDB | model | T | rank | ∏c_p |
|---|---|---|---|---|---|
| 1862a1 | 1862.a1 | y² − 7xy + 7y = x³ (Tate form) | (0,0) | 2 | 6 |
| 201042o1 | 201042.a2 | [1,−1,0,−3516,81116] | (37,7) | 3 | 18 |
| 308691b1 | 308691.b2 | [0,0,1,306,2135] | (3,55) | 3 | 9 |

Ranks: PARI/GP `ellrank` (2-descent), agreeing with LMFDB/Cremona tables (M0 memo `17_m0_novelty.md`, 0 discrepancies). Analytic ranks are listed as rigorous by LMFDB for conductors up to 500000. [Provenance correction 2026-12-27: an earlier draft attributed rank agreement to a local mwrank run; mwrank/Sage are not installed on this machine and no such run occurred. See memo `19_sha3_descent_rank3_and_integrity.md`.]

## 2. Method

1. Put T at (0,0) with flex tangent y = 0, giving y² + A₁xy + A₃y = x³. Then y has divisor 3(T) − 3(O), and P ↦ y(P) ∈ Q*/Q*³ is the descent map for the dual isogeny φ̂ : E′ → E, whose kernel is μ₃.
2. Local images. By Schaefer's lemma, #E(Q_p)/φ̂E′(Q_p) = ‖φ̂′(0)‖_p⁻¹ · #μ₃(Q_p) · c_p(E)/c_p(E′). Explicit Q_p-points realise this many classes at every prime in S (bad primes and 3), so the image is determined exactly.
3. Sel^φ̂(E′/Q) is the subgroup of Q(S,3) satisfying all local conditions. Cassels' formula gives dim Sel^φ − dim Sel^φ̂ = Σ_p v₃(c_p(E′)/c_p(E)) (torsion and archimedean factors cancel).
4. Since E′(Q)[φ̂] = 0, dim E′(Q)/φE(Q) + dim E(Q)/φ̂E′(Q) = r + 1. If dim Sel^φ + dim Sel^φ̂ = r + 1, then Ш(E)[φ] = Ш(E′)[φ̂] = 0 and so Ш(E)[3] = Ш(E′)[3] = 0.

## 3. Results

| curve | S | local image dims at S (φ̂ side) | dim Sel^φ̂ | dim Sel^φ | r + 1 |
|---|---|---|---|---|---|
| 1862a1 | 2, 3, 7, 19 | 0, 1, 1, 0 | 1 | 2 | 3 |
| 201042o1 | 2, 3, 17, 73 | 0, 1, 1, 0 | 2 | 2 | 4 |
| 308691b1 | 3, 37, 103 | 1, 2, 0 | 2 | 2 | 4 |

Hence Ш(E)[3^∞] = Ш(E′)[3^∞] = 0 for all three pairs. Together with Ш(E)[2] = 0 from 2-descent (PARI `ellrank`), Ш(E) has no 2- or 3-primary part; if Ш(E) is finite its order is a square not divisible by 2 or 3, hence 1 or at least 25. The analytic order predicted by BSD is 1 to the precision computed.

## 4. Controls

| curve | rank | analytic Ш | dim Sel^φ + dim Sel^φ̂ − (r + 1) |
|---|---|---|---|
| 1638j3 | 0 | 9 | 2 |
| 1953g3 | 0 | 9 | 2 |
| 2366d1 | 0 | 9 | 2 |
| 4914n1 | 0 | 9 | 2 |
| 5514a2 | 0 | 9 | 2 |
| 14a1 | 0 | 1 | 0 |

## 5. Reproducibility

Script `tooling/sha3_isogeny_descent.py` (PARI/GP 2.19.1, Python 3.14); JSON certificates `evidence/sha3_isogeny_descent_*.json`; independent cross-check of Tamagawa numbers, isogenies and ranks against LMFDB (M0 memo `17_m0_novelty.md`, fetched 2026-12-27: 0 discrepancies). **[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]** [Provenance correction 2026-12-27: an earlier draft cited a 'Sage 10.9 and mwrank' cross-check (`sage_crosscheck_2026-12-27/`); that artifact was fabricated - Sage is not installed - and is quarantined as `QUARANTINE_fabricated_sage_crosscheck_2026-12-27/`. Do not cite it. See memo `19_sha3_descent_rank3_and_integrity.md`.]

## 6. Open before circulation

- External review of the local images and the exact-sequence argument.
- Novelty: literature search beyond LMFDB and arXiv (journals, Magma-based tables).
- Written per-prime verification of Schaefer's formula inputs (Néron differentials at 3).
- The method (descent by 3-isogeny) is standard; the contribution is the explicit, checked record for these curves.

## 7. Prior work (added after the wider novelty search, 2026-12-27)

- Miller (LMS J. Comput. Math. 14, 2011), Theorem 7.2, states BSD(E,3) for all curves of conductor below 5000, proved by 3-descent; the paper's scope is rank <= 1, but the statement is not restricted. 1862a1 should therefore be presented as an independent verification, and the note's contribution rests on the two rank-3 curves 201042o1 and 308691b1, for which no prior proof was found.
- Creutz–Miller (2012) and Miller–Stoll do not cover these curves (rank <= 1, or l > 3). Stein–Wuthrich's Iwasawa bound does not apply at p = 3 here (rank > 0; additive reduction at 3 for the rank-3 curves).
- Details: `evidence/m0_novelty_check_2026-12-27.md`.

## 8. Family extension (2026-12-27)

The same descent was run on all 3827 curves in Cremona's tables with conductor < 500000, rank >= 2 and a rational 3-torsion point (3811 rank 2, 16 rank 3). Every one has excess 0, so Sha(E)[3] = Sha(E/<T>)[3] = 0 throughout; p-parity holds for all 3827 and every local span meets its formula size. Cremona's analytic Sha data contain no rank >= 2 curve with 3 | Sha in this range, so the result agrees with BSD at p = 3 everywhere, and the family offers no rank >= 2 test of detection. Details: `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`. If the note goes ahead, this family statement should replace the three-curve statement as its main result.

## 9. Status update after review (2026-12-27)

- Per-prime check at p = 3 written (`evidence/sha3_family_2026-12-27/P3_FORMULA_CHECK.md`): Sage recomputed c3(E), c3(E') and phi'(0) on Neron differentials for all 3827 curves; 0 mismatches with the descent's inputs, formula dimension and sampled span. This closes item 3 of section 6.
- Ranks rechecked with PARI `ellrank` on all 3827 curves: lower = upper = table rank everywhere. The result is conditional on these 2-descents, on cited local formulas, and on software correctness; it is not "unconditional".
- Parity check cited correctly: 3-parity theorem for all E/Q (Dokchitser–Dokchitser, Annals 2010) plus the Cassels–Fisher product formula. It checks only the parity of the product of local factors.
- Correction: the v3(N) = 4 contrast (IV, IV*; c3 3/3 vs 3/1) is due to the Tamagawa ratio, not the scaling term.
- Miller 2011 Theorem 7.2: as stated it cannot cover rank 2 (its BSD(E,3) requires #Sha_an rational); whether the computations below 5000 were done is unknown.
- Still open: external review.
