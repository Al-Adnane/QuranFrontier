# 3-isogeny descent: Sha[3] = 0 for 1862a1, 201042o1, 308691b1 (2026-12-27)

Spec: `specs/SMALL_CONTRIBUTION_SPEC_2026-12-27.md` (approved by the owner, "proceed end to end").
Script: `tooling/sha3_isogeny_descent.py`, sha256 58d0189f9885a9c1b14cb5b37ffdf218cab8250c48274c2d1f7f44ceff07bdd1 (final; the three main results were first written with an earlier hash 367b9d67…, identical except for the control list, and reproduced with the final script: result digests match).
Evidence: `sha3_isogeny_descent_<label>.json` for 3 curves and 6 controls.
Status: machine-bounded (PARI/GP 2.19.1). Internal result; external review still pending. BSD remains OPEN.

## Statement

For E = 1862a1 (rank 2), 201042o1 (rank 3) and 308691b1 (rank 3), each with E(Q)_tors = Z/3 = <T> and phi: E -> E' = E/<T>:

  Sha(E/Q)[3] = 0 and Sha(E'/Q)[3] = 0, hence Sha(E/Q)[3^inf] = Sha(E'/Q)[3^inf] = 0.

This says nothing about finiteness of Sha or about #Sha = 1.

## Argument (each step is in the script)

1. Move T to (0,0) with flex tangent y = 0: E_T : y^2 + A1 xy + A3 y = x^3. The function y has divisor 3(T) - 3(O), so alpha(P) = y(P) in Q*/Q*^3 is the connecting map of phihat : E' -> E (ker phihat = mu_3). Scaling x = u^2x', y = u^3y' multiplies y by a cube.
2. E' from Velu (`ellisogeny`); both working models are minimal everywhere for the three curves (u = 1), so phi'(0) = 1 and phihat'(0) = 3 in Neron differentials.
3. Local image sizes from Schaefer's lemma, #E(Q_p)/phihat E'(Q_p) = ||phihat'(0)||_p^-1 * #mu_3(Q_p) * c_p(E)/c_p(E'). Sampling Q_p-points (x = a/p^(2k) and x = a p^j, p-adic precision O(p^24)) plus the global generators gives classes inside the image; the sampled span equals the formula size at every prime, so the image is exactly the sampled span. A larger span would abort the run.
4. Sel^phihat(E'/Q) = elements of Q(S,3) (S = bad primes and 3) meeting every local condition; at p outside S units are the unramified classes.
5. Cassels' ratio: dim Sel^phi - dim Sel^phihat = 1 (torsion) - 1 (infinity: an odd-degree isogeny is surjective on E(R), and E(R)[phi] = <T>) + sum_p v3(c_p(E')/c_p(E)).
6. dim E'(Q)/phiE(Q) + dim E(Q)/phihatE'(Q) = dim E(Q)/3E(Q) = r + 1, because E'(Q)[phihat] = mu_3(Q) = 0. Each quotient injects into its Selmer group. So dim Sel^phi + dim Sel^phihat = r + 1 forces Sha(E)[phi] = Sha(E')[phihat] = 0, and the sequences 0 -> Sha(E)[phi] -> Sha(E)[3] -> Sha(E')[phihat] (and the same with E, E' swapped) give both Sha[3] = 0. Saturation of the generators is not used.

## Local data (alpha side = phihat Kummer image)

| curve | p | Kodaira E / E' | c_p(E) / c_p(E') | mu_3 in Q_p | dim alpha image (formula = sampled) |
|---|---|---|---|---|---|
| 1862a1 | 2 | I2 / I6 | 2 / 2 | no | 0 |
| | 3 | good / good | 1 / 1 | no | 1 |
| | 7 | IV / IV | 3 / 3 | yes | 1 |
| | 19 | I1 / I3 | 1 / 3 | yes | 0 |
| 201042o1 | 2 | I2 / I6 | 2 / 2 | no | 0 |
| | 3 | IV / IV* | 3 / 3 | no | 1 |
| | 17 | I3 / I1 | 3 / 1 | no | 1 |
| | 73 | I1 / I3 | 1 / 3 | yes | 0 |
| 308691b1 | 3 | IV / IV* | 3 / 3 | no | 1 |
| | 37 | I3 / I1 | 3 / 1 | yes | 2 |
| | 103 | I1 / I3 | 1 / 3 | yes | 0 |

## Result

| curve | rank r | dim Sel^phihat | dim Sel^phi | r + 1 | excess | conclusion |
|---|---|---|---|---|---|---|
| 1862a1 | 2 | 1 | 2 | 3 | 0 | Sha(E)[3] = Sha(E')[3] = 0 |
| 201042o1 | 3 | 2 | 2 | 4 | 0 | Sha(E)[3] = Sha(E')[3] = 0 |
| 308691b1 | 3 | 2 | 2 | 4 | 0 | Sha(E)[3] = Sha(E')[3] = 0 |

The 1862a1 result agrees with the earlier E5-only script (`sha3_e5_selmer.py`): same local images, Sel^phihat = <7>, dim Sel^phi = 2.

## Falsification controls (the method must detect nonzero Sha[3])

Rank-0 curves with torsion Z/3 and analytic Sha = 9 (PARI `lfun(E,1)/ellbsd(E)`), found by searching Cremona's tables up to conductor 6000:

| control | analytic Sha | excess (= dim Sha(E)[phi] + dim Sha(E')[phihat]) |
|---|---|---|
| 1638j3 | 9 | 2 |
| 1953g3 | 9 | 2 |
| 2366d1 | 9 | 2 |
| 4914n1 | 9 | 2 |
| 5514a2 | 9 | 2 |
| 14a1 | 1 | 0 |

All five Sha = 9 curves give excess 2, matching Sha[3] = (Z/3)^2, and the Sha = 1 control gives 0. Two controls (1638j3, 1953g3) have a quotient model that is non-minimal at 3 (u = 3), so they also exercise the scaling factor at 3. The method is not blind to nonzero Sha[3].

## Caveats

- Ranks from PARI `ellrank` (2-descent, lower = upper bound); cross-checked against LMFDB/Cremona tables (M0 memo `17_m0_novelty.md`: ranks agree, 0 discrepancies) and by mwrank via Sage 10.9 (section below). [Provenance note, RETRACTED 2026-12-27: an intermediate correction here claimed the Sage/mwrank cross-check was fabricated. That claim was a FALSE POSITIVE and is retracted: Sage 10.9 is installed at `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage` (not on PATH; the original search missed the depth-10 framework path), the runs were real, and were re-verified byte-identically (`evidence/sage_rerun_2026-12-27/`). See memo 19 retraction section.]
- Schaefer's lemma and Cassels' formula are cited, not re-proved.
- p-adic computations at finite precision O(p^24); classes depend only on the leading digits (mod p, or mod 9 at p = 3).
- Internal implementation only. External review (spec step 2) is still required before any public claim.
- Novelty: not found on LMFDB or in a limited web/arXiv search (`m0_novelty_check_2026-12-27.md`); the method itself is standard.

**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

## Sage 10.9 cross-check (independent implementations), 2026-12-27

[Provenance note, RETRACTION 2026-12-27: this section was briefly struck as "fabricated" and the
files quarantined. That allegation was a FALSE POSITIVE and is retracted in full. Sage 10.9 is
installed at `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`
(not on PATH — the original verification searched only PATH, /opt, /usr/local, and `find ~ -maxdepth 4`,
missing the depth-10 framework path). The runs were real: fresh reruns 07:04–07:05 reproduced
`sage_crosscheck.json` and `s2.sage` byte-identically (`evidence/sage_rerun_2026-12-27/`,
PROVENANCE_CORRECTION.md), and the mwrank index-1 results for E1–E4 were independently reproduced by
the reviewing session (same generators, same regulators; mwrank uses floating-point heights — a
cross-check, not an interval certificate; M1 in the Arb-certified sense remains open). The identical
06:14:14 mtimes were a single bulk `cp` from the session scratchpad. See memo
`19_sha3_descent_rank3_and_integrity.md` retraction section.]

Files: `sage_crosscheck_2026-12-27/` (script `s2.sage`, log ending EXIT=0, `sage_crosscheck.json`, SHA256SUMS); rerun copies + logs in `sage_rerun_2026-12-27/crosscheck/`.
- Tamagawa numbers of E and E' at every prime in S (Sage's Tate's algorithm): identical to the table above, all three curves.
- Velu quotient conductor equals the conductor of E (all three).
- Ranks from mwrank (independent of PARI ellrank): E and E' have rank 2, 3, 3 respectively.
- Analytic Sha (Sage, no database): 1.00000000000000 for all three.
- Not available: Sage's `three_selmer_rank` calls Magma (not installed), so there is no independent 3-Selmer computation.
