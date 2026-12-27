# DRAFT (not for circulation before external review) [SUPERSEDED 2026-12-27 as the main statement: the frozen claim is the 3,827-curve family (specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md, evidence/SHA3_NOTE_README.md); the note is being written in paper/. This draft is kept as a record.]

# The 3-primary Tate–Shafarevich group of three elliptic curves of rank 2 and 3 with a rational 3-isogeny

## Abstract

For the elliptic curves 1862a1 (rank 2), 201042o1 and 308691b1 (rank 3), each with a rational point of order 3, we show by descent via the 3-isogeny φ : E → E/⟨T⟩ that Ш(E/Q)[3] = 0 and Ш(E′/Q)[3] = 0 for E and its isogenous curve E′. The local images are fixed by Schaefer's formula and realised by explicit p-adic points; the method is checked against five curves of rank 0 whose analytic Ш has order 9, where it detects Ш[3] ≅ (Z/3)² in every case. [UPDATED 2026-12-27: detection is now also shown on 28 rank-1 curves with analytic Sha = 9; see section 10.] Nothing here bears on the finiteness of Ш or on the full Birch and Swinnerton-Dyer conjecture for these curves.

## 1. Curves

| Cremona | LMFDB | model | T | rank | ∏c_p |
|---|---|---|---|---|---|
| 1862a1 | 1862.a1 | y² − 7xy + 7y = x³ (Tate form) | (0,0) | 2 | 6 |
| 201042o1 | 201042.a2 | [1,−1,0,−3516,81116] | (37,7) | 3 | 18 |
| 308691b1 | 308691.b2 | [0,0,1,306,2135] | (3,55) | 3 | 9 |

Ranks: PARI/GP `ellrank` (2-descent) and mwrank (Sage 10.9) agree, and LMFDB/Cremona tables agree (M0 memo `17_m0_novelty.md`, 0 discrepancies). Analytic ranks are listed as rigorous by LMFDB for conductors up to 500000. [Provenance note, RETRACTED 2026-12-27: an intermediate correction struck the mwrank attribution as fabricated; that claim was a FALSE POSITIVE and is retracted — Sage 10.9 is installed at `~/Applications/SageMath-10-9.app/...` (not on PATH) and the mwrank runs are real (`evidence/sage_rerun_2026-12-27/`). See memo 19 retraction section.]

## 2. Method

1. Put T at (0,0) with flex tangent y = 0, giving y² + A₁xy + A₃y = x³. Then y has divisor 3(T) − 3(O), and P ↦ y(P) ∈ Q*/Q*³ is the descent map for the dual isogeny φ̂ : E′ → E, whose kernel is μ₃.
2. Local images. By Schaefer's lemma, #E(Q_p)/φ̂E′(Q_p) = ‖φ̂′(0)‖_p⁻¹ · #μ₃(Q_p) · c_p(E)/c_p(E′). Explicit Q_p-points realise this many classes at every prime in S (bad primes and 3), so the image is determined exactly.
3. Sel^φ̂(E′/Q) is the subgroup of Q(S,3) satisfying all local conditions. Cassels' formula gives dim Sel^φ − dim Sel^φ̂ = Σ_p v₃(c_p(E′)/c_p(E)) + v₃(φ′(0)_N) (torsion and archimedean factors cancel); the last term vanishes for the three named curves (u_E = u_E′ = 1) but is 1 for 722 family curves. [Corrected 2026-12-27 per T-004/T-005.]
4. Since E′(Q)[φ̂] = 0, dim E′(Q)/φE(Q) + dim E(Q)/φ̂E′(Q) = r + 1. If dim Sel^φ + dim Sel^φ̂ = r + 1, then Ш(E)[φ] = Ш(E′)[φ̂] = 0 and so Ш(E)[3] = Ш(E′)[3] = 0.

## 3. Results

| curve | S | local image dims at S (φ̂ side) | dim Sel^φ̂ | dim Sel^φ | r + 1 |
|---|---|---|---|---|---|
| 1862a1 | 2, 3, 7, 19 | 0, 1, 1, 0 | 1 | 2 | 3 |
| 201042o1 | 2, 3, 17, 73 | 0, 1, 1, 0 | 2 | 2 | 4 |
| 308691b1 | 3, 37, 103 | 1, 2, 0 | 2 | 2 | 4 |

Hence Ш(E)[3^∞] = Ш(E′)[3^∞] = 0 for all three pairs. Together with Ш(E)[2] = 0 from 2-descent (PARI `ellrank`), Ш(E) has no 2- or 3-primary part; if Ш(E) is finite its order is a square not divisible by 2 or 3, hence 1 or at least 25. The analytic order predicted by BSD is 1 to the precision computed.

**Reconciliation (memo 27, 2026-12-27):** the φ̂-descent lattice for 201042o1 is E₂(Q)/φE(Q) ≅ (Z/3)² and E(Q)/φ̂E₂(Q) ≅ (Z/3)² (sum r+1 = 4), computed in a *saturated* Mordell–Weil basis for E₂(Q) (the raw `ellrank` generators have saturation index 3). The earlier bounds dim Sel^φ̂ ≥ 3, dim Sel^φ ≥ 1 and the claim that the Kummer map α=[y] is not the descent map (memo 12) are withdrawn: with dim E(Q)/φ̂E₂(Q) = 2 the dimension coincidence dim(im α) = dim E(Q)/φ̂E₂(Q) = 2 forces ker α = φ̂E₂(Q), so α is a valid φ̂-descent map. The descent dims (2,2), Cassels ratio exponent 0, excess 0 and Ш[3] = 0 are unaffected. (Ш[3] = 0 ⇒ Ш[3^∞] = 0 unconditionally, by the socle argument: a nonzero element of 3-power order has a nonzero multiple of order 3.)

**General caveat (any lattice/quotient index):** always saturate the Mordell–Weil basis (`ellsaturation`) before expressing an isogeny image as a coordinate matrix; an unsaturated basis of index k scales the quotient order by k and can invert a Selmer lower bound. (Concrete lesson: 201042o1's E₂ had index 3; 308691b1's bases index 1.)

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

Script `tooling/sha3_isogeny_descent.py` (PARI/GP 2.19.1, Python 3.14); JSON certificates `evidence/sha3_isogeny_descent_*.json`; independent cross-check of Tamagawa numbers, isogenies and ranks against LMFDB (M0 memo `17_m0_novelty.md`, fetched 2026-12-27: 0 discrepancies) and with Sage 10.9/mwrank (`evidence/sage_crosscheck_2026-12-27/`, rerun-verified byte-identically in `evidence/sage_rerun_2026-12-27/`). **[RETRACTED 2026-12-27: the "fabricated" finding that briefly replaced this citation is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

## 6. Open before circulation

- External review of the local images and the exact-sequence argument.
- Novelty: literature search beyond LMFDB and arXiv (journals, Magma-based tables).
- Written per-prime verification of Schaefer's formula inputs (Néron differentials at 3). [CLOSED 2026-12-27: see section 9 and evidence/sha3_family_2026-12-27/P3_FORMULA_CHECK.md.]
- The method (descent by 3-isogeny) is standard; the contribution is the explicit, checked record for these curves.

## 7. Prior work (added after the wider novelty search, 2026-12-27)

Prior work. Miller (LMS J. Comput. Math. 14 (2011) 327–350, arXiv:1010.2431) proves BSD(E, p) for curves of conductor N < 5000 of analytic rank at most 1. The published Theorem 8.2 (p. 342) carries the rank clause explicitly ("If E/Q has conductor N < 5000 and ran(E) ⩽ 1, then BSD(E, 3) is true"); the arXiv v3 statement of the same theorem (Thm 7.2) omits it; and the published scope sentence ("Throughout, E will denote an elliptic curve defined over Q of analytic rank zero or one.", p. 329), the achievement count 16714/16725 (= 7914 rank-0 + 8811 rank-1 isogeny classes, p. 342), and the paper's own statement that #X(Q, E)an "is not even known to be a rational number for a single curve such that ran(E/Q) > 1" (p. 328) together confirm that nothing is proved at rank 2 — the paper records only the approximate observation "Every rank-two curve in this range has #X(Q, E)an ≈ 1.000000" (p. 342). The label "1862" occurs nowhere in either version (text search of the fetched arXiv v3 and published PDFs, 2026-12-27), 1862a1 is not among the 31 curves of published Table 2 (all of rank 0, independently verified with PARI 2.19.1 + Cremona elldata), and 1862a1 has rank 2; consequently our conditional result is not anticipated by Miller 2011.

Cremona–Mazur (Experiment. Math. 9 (2000) 13–28) list 1862A (= 1862a1, the Γ₀(N)-optimal curve of class 1862a), 2366E (= 2366e1), 4396C (= 4396c1) and 4655C (= 4655c1) as rank-2 "explanatory" congruent curves F with trivial analytic Š ("trivial X but Mordell-Weil rank 2", p. 14); that data is explicitly conditional on BSD (p. 13: "Let us therefore officially assume the truth of the Birch and Swinnerton-Dyer conjecture for the rest of this article") and based on an unchecked saturation assumption (p. 14: "We have only checked this in some cases"). It is therefore BSD-conditional analytic-order data for four family curves, not a proof or certified computation of Ш[3] = 0.

Search honesty: these searches are limited — paywalled journals beyond the fetched items were not searched, MathSciNet was accessed only via web search, and the full texts of Miller–Stoll, Creutz–Miller, Creutz's thesis, Schaefer–Stoll (published), Groen–Top and the 2026 rank-2 papers were not read (abstracts/snippets only); absence of evidence from these searches is not proof of novelty.

Details: `evidence/m0_novelty_check_2026-12-27.md`.

## 8. Family extension (2026-12-27)

The same descent was run on all 3827 curves in Cremona's tables with conductor < 500000, rank >= 2 and a rational 3-torsion point (3811 rank 2, 16 rank 3). Every one has excess 0, so Sha(E)[3] = Sha(E/<T>)[3] = 0 throughout; p-parity holds for all 3827 and every local span meets its formula size. Cremona's analytic Sha data contain no rank >= 2 curve with 3 | Sha in this range, so the result agrees with BSD at p = 3 everywhere, and the family offers no rank >= 2 test of detection. Details: `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`. If the note goes ahead, this family statement should replace the three-curve statement as its main result. Effective-N framing: the 3827 curves span 3563 isogeny classes; the 264 same-class curves are dependent verifications, so the effective independent content is counted by classes (isogeny invariance on 3-primary parts; each descent proves both sides of its 3-isogeny pair).

## 9. Status update after review (2026-12-27)

- Per-prime check at p = 3 written (`evidence/sha3_family_2026-12-27/P3_FORMULA_CHECK.md`): Sage recomputed c3(E), c3(E') and phi'(0) on Neron differentials for all 3827 curves; 0 mismatches with the descent's inputs, formula dimension and sampled span. This closes item 3 of section 6.
- Ranks rechecked with PARI `ellrank` on all 3827 curves: lower = upper = table rank everywhere. The result is conditional on these 2-descents, on cited local formulas, and on software correctness; it is not "unconditional".
- Parity check cited correctly: 3-parity theorem for all E/Q (Dokchitser–Dokchitser, Annals 2010) plus the Cassels–Fisher product formula. It checks only the parity of the product of local factors.
- Correction: the v3(N) = 4 contrast (IV, IV*; c3 3/3 vs 3/1) is due to the Tamagawa ratio, not the scaling term.
- Still open: external review.

## 10. Status update (2026-12-27, later)
- Positive-rank controls: 28 / 28 rank-1 curves with analytic Sha = 9 give excess 2 (17 with split (0,4), where Sha(E)[3] = (Z/3)^2 is proved by the descent alone; 11 with split (1,3), where dim Sha(E)[3] = 2 is proved by the descent alone via a rational-point computation (`paper/checks/alpha_T_check.out`; 2026-12-27 correction in CONTROLS_RESULT.md)). `evidence/sha3_positive_rank_controls_2026-12-27/`.
- Self-contained argument written: proof sketch of Schaefer's lemma, the image at each prime, Cassels' ratio, the dimension squeeze, the E5 audit prime by prime, and where Cassels–Tate is and is not used (`specs/SHA3_P3_PROOF_2026-12-27.md`). This answers section 6 items 1 and 3 in draft form. External review is still open.
- Built-in checks: `sha3_e5_selmer.py --check` and `sha3_probe.py --check` both print "check OK" (exit 0).


**[CORRECTION 2026-12-27, Miller 2011] An earlier correction here read the arXiv v3 Theorem 7.2 as covering rank-2 curves; that is withdrawn.** The published LMS version (Theorem 8.2, p. 342) explicitly restricts to ran(E) <= 1, and Definition 1.1 includes rationality of #Sha_an, so the published theorem does not cover the 8 rank-2 family curves below 5000. No published per-curve statement was found for them; claim no priority. Details: `research_notes/bsd_10_agents/22_miller_2011_resolution.md`.
