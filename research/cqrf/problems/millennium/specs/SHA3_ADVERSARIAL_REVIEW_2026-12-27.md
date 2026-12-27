# Adversarial review of the Sha[3] = 0 family argument (agent D, 2026-12-27)

Scope: `specs/SHA3_P3_PROOF_2026-12-27.md`, `tooling/sha3_isogeny_descent.py`, `tooling/sha3_family_run.py`, the family results in `evidence/sha3_family_2026-12-27/` and the positive-rank controls. Aim: break the argument. Nothing was edited except this file. Scratch scripts and outputs are in `/private/tmp/claude-501/-Users-mac-Desktop-QuranFrontier/3b6af33c-a1a7-4251-838b-897d9eb67ec6/scratchpad/agentD/` (a temporary folder; the scripts are short and can be rerun). BSD remains OPEN; nothing below bears on it.

Severity scale: FATAL (claim false or unsupported), MAJOR (gap needing a fix or citation), MINOR (wording or hardening), OK-VERIFIED (attacked and survived, test stated).

## Summary

- FATAL: 0
- MAJOR: 1 (D-2: Cassels' formula is cited without a theorem number and is not proved; it is strongly supported by computation)
- MINOR: 6 (D-M1 to D-M6)
- OK-VERIFIED: 11

The strongest new evidence is an out-of-sample calibration (D-T1). The unmodified descent code was run on all 995 Cremona curves of conductor at most 2500 with rank 0 or 1 and a rational point of order 3. Its output matched analytic Sha on both E and E' = E/<T> for every curve.

## D-T1. Out-of-sample calibration (new test)

Method: I listed every curve in PARI elldata with conductor <= 2500, rank <= 1 and 3 | #torsion (995 curves). For each I computed analytic Sha with `lfun` and `ellbsd`, using the elldata generator for rank 1. Then I ran `sha3_isogeny_descent.run` unchanged (scratch `runcal.py`, `cal_results.jsonl`).

- 0 errors; every local span meets the Schaefer size.
- Excess 0 on 942 curves. Every one has Sha_an(E) in {1, 4}, so no 3-part. For the 564 of rank 0, Sha_an(E') was also computed: none is divisible by 3. That agrees with the claim Sha(E')[3] = 0.
- Excess 2 on 53 curves, all rank 0, every one explained:
  - 3 have Sha_an(E) = 9 and Sha_an(E') = 1: the controls 1638j3, 1953g3, 2366d1.
  - 49 have Sha_an(E) = 1 and Sha_an(E') = 9, with split (dim Sel^phihat, dim Sel^phi) = (3, 0). So Sha(E)[phi] = 0 and Sha(E')[phihat] = (Z/3)^2, exactly as predicted.
  - 1 (2310t4) has Sha_an(E) = 4 and Sha_an(E') = 36.
- Implication for the note: excess > 0 can come from E' alone. The note should say explicitly that the method detects 3-torsion in Sha of E or of E'. These 50 extra cases are a further calibration set, 49 of them in the "Sha on E' only" direction, which the current 33 controls do not cover.

## Findings by point

**1. Orientation of alpha (OK-VERIFIED).** The function y on y^2 + A1xy + A3y = x^3 has div(y) = 3(T) - 3(O). Through the Weil pairing e_phi, the map P -> y(P) is the connecting map E(K)/phihat E'(K) -> H^1(K, E'[phihat]) = H^1(K, mu_3). This is the cube analogue of Silverman X.4.9, where x(P) is the 2-isogeny case. The local condition is therefore the image of E(Q_p), as the code uses.
- Test: a mis-orientation would make the Schaefer size at p disagree with the sampled span wherever c_p(E) != c_p(E'). The sampled span is a lower bound and the code aborts if it exceeds the formula. All primes of all 3827 family curves meet the formula exactly, including 1980 + 981 + 817 curves with nontrivial Tamagawa ratios.
- Example where it matters: E5 at p = 19, I1 (c = 1) against I3 (c = 3). Image dimension 0 for E; the E' side would give 2.

**2. Cassels' formula (MAJOR, citation only; the mathematics is corroborated).**
- The direction (Sel^phi over Sel^phihat, torsion factor #E(Q)[phi]/#E'(Q)[phihat], local factors coker over ker of phi_v, real-place factor 1/3) is the standard one.
- Test: inverting the ratio would give negative excess on 854 family curves (-2 on 817, -6 on 33, -4 on 4). That is impossible, so the inverted direction is excluded. D-T1 matches analytic Sha on E and E' for 995 further curves.
- Gap: the proof cites "J. reine angew. Math. 217 (1965), Lemma" with no number, and Sel^phi is never built. Fix: give the exact statement and numbering (Cassels VIII, or the form in Schaefer–Stoll 2004 or Dokchitser–Dokchitser) and include agent E's direct Sel^phi check.

**3. p = 3 scaling (OK-VERIFIED).**
- With PARI's [u,r,s,t], x = u^2X + r and y = u^3Y + ..., so omega_min = u * omega_model. Velu's map from `ellisogeny` is normalized: for E5, X = x - 49/x + 49/x^2 and Y = y + O(1). So phi'(0)_N = u_E'/u_E, as in the code.
- Independent test (scratch `period.gp`): phi'(0)_N = 3 * Omega(E')/Omega(E), using real periods over all components of the minimal models. This is exactly 3 for 6201e2, 5814k2 and 8001g2 (u_E' = 3), and exactly 1 for 5988b1, 5427b1 and 1862a1 (u = 1).

**4. Selmer over S (OK-VERIFIED).** At good p != 3 the image of E(Q_p) is the unramified subgroup. Its size, #mu_3(Q_p) * 1, equals #(units/cubes). So a Selmer class has valuation 0 mod 3 outside S, and -1 is a cube, so Q(S,3) is spanned by the primes of S. The prime 3 is always added (`S = bad U {3} U primes of A3`). Primes of A3 where the model is not minimal get c = 1 on both sides, which is harmless.

**5. Local image exactness and precision (OK-VERIFIED; one MINOR hardening, D-M3).** The sampled span is at most the true image, and equality is required. A wrongly classified sample would push the span above the formula, and the code aborts in that case. Measured relative precision of the sampled y on 12 random family curves (scratch `prec.py`):
- p = 3: minimum 6 digits, against 2 needed for the unit class mod 9;
- other odd p: at least 6;
- p = 2: minimum 1 digit, which is enough because only the valuation is used at p = 2.

**6. Torsion and the exact sequence (OK-VERIFIED).** E(Q)[3] is Z/3 for every curve over Q, since Z/3 x Z/3 needs mu_3 in Q. The family torsion is [3], [6] or [6,2]. ker phihat is isomorphic to Hom(Z/3, mu_3), which is mu_3, by the Weil pairing, so E'(Q)[phihat] = 0. The sequence 0 -> E'(Q)[phihat]/phi(E(Q)[3]) -> E'(Q)/phiE(Q) -> E(Q)/3E(Q) -> E(Q)/phihatE'(Q) -> 0 is correct. The final step, Sha(E)[3] into Sha(E')[phihat] with kernel Sha(E)[phi], and its mirror for E' are correct.

**7. Real place (OK-VERIFIED; MINOR wording, D-M4).** The cokernel is trivial because phi(E(R)) contains phi(phihat(E'(R))) = 3E'(R) = E'(R). E'(R) is S^1 or S^1 x Z/2, and 3 is odd. The doc's "component groups have order 1 or 2, so surjective" skips this step.

**8. Rank input (OK-VERIFIED).** The Selmer dimensions do not depend on r. The descent gives r_true + dim Sha(E)[phi] + dim Sha(E')[phihat] = dim Sel^phi + dim Sel^phihat - 1. So a table rank that is too high would hide a nonzero Sha; a rank that is too low cannot happen silently. The claim therefore needs a lower bound of r independent points.
- Test: PARI `ellrank` gives r_lo = r_hi = table rank for all 3827 labels (`rank_check/chunk_*.out`). r_lo comes from points actually found.
- MINOR (D-M5): the family-mode code does not itself check that the generators are independent (a nonzero regulator).

**9. Schaefer's lemma sketch (OK-VERIFIED).** The filtration indices c * #A~_ns(k) * q^(n-1) are right, and #A~_ns(k) = #B~_ns(k) holds in all reduction types; additive is G_a in both. The formal-group step is exact, not first order: log_B o psi = psi'(0) log_A, for n > e/(p-1). Wild additive reduction at 3 needs nothing extra. The E5 audit table was recomputed with `elllocalred`: every Kodaira type, Tamagawa number and a_p agrees, and the products are 6 and 18.

**10. Other.**
- D-M1 (MINOR, must fix): Section 5 gives E5 as "y^2 = x^3 - 7x^2 + 7x, T = (0,0)". That curve has conductor 588, and (0,0) has order 2 on it. The model actually used is [a1,a2,a3,a4,a6] = [-7,0,7,0,0], that is y^2 - 7xy + 7y = x^3, which `ellidentify` gives as 1862a1; E' is 1862a2.
- D-M2 (MINOR): `ratio_from_local_dims` is advertised as a "duality cross-check" of the Cassels ratio. Algebraically it is identical to `cassels_ratio_exp` for every input, so it can never fail. Relabel it or drop it.
- D-M3 (MINOR): add an assertion that the relative p-adic precision of each sampled y is at least 2 at p = 3 and at least 1 elsewhere.
- D-M6 (MINOR): the family "parity check" w(E) = (-1)^(local Cassels exponent) does not change if the Tamagawa ratio or the u ratio is inverted. It tests the parity of the local factors, not their direction, and should be described that way. The direction is pinned by finding 2 and D-T1.
