# Specification and verification document: an independent 3-isogeny descent (2026-12-27)

Status: SPECIFICATION ONLY, awaiting the owner's approval. Nothing here has been built or run. BSD remains OPEN; nothing here bears on it. This spec does not touch the paper.

## 0. Why, and what "independent" can and cannot mean
Every Selmer result in this project comes from one lineage: `sel_phi_direct.py` and the descent tool, both written in this project, both using PARI for number-field and local arithmetic. Magma's 3-descent (Cremona-Fisher-O'Neil-Simon-Stoll) is the only other implementation known to me; no open one was found (search of 2026-12-27, one round, not exhaustive). The free Magma calculator answered "currently unavailable" on 2026-12-27, so it cannot serve as the check.

This spec builds a second implementation that differs from the first in three ways that matter:
1. No PARI, no Sage: pure Python integers and fractions, plus a small Z[omega] module for later stages.
2. A different method for the local conditions. The existing code computes local images of the Kummer map. The new code tests directly whether the genus-one torsor for each class d has a point over Q_p, and produces a machine-checkable certificate for each yes or no.
3. A different decomposition of the work: Stage 1 uses only rational arithmetic.

What it cannot be: independent of me. Same author, same mathematics. A conceptual error that I would repeat (for example a wrong local condition at 3 or at infinity) could survive. The mitigations are in section 6 (published examples, known-point images, closure tests, planted bugs). This is a second implementation, not an outside confirmation. An outside reproduction (someone with Magma) stays the stronger evidence and is not replaced by this.

## 1. Goal
Compute dim Sel^phihat(E') for curves E: y^2 + a1 x y + a3 y = x^3 (Tate form, rational 3-torsion point (0,0)) with code that shares no library or algorithm with the existing tool, and compare with the stored results.

Non-goals: no claim about the family beyond the curves actually run; no Cassels-Tate pairing; no torsor-to-point search; no BSD claim; no use of LMFDB, no database download.

## 2. Mathematics to be used (to be checked against the source before coding)
- For E in Tate form, the phihat-descent classes d in Q*/Q*^3 are represented by the plane cubic C_d: d X^3 + Y^3 + (a3/d) Z^3 = a1 X Y Z, whose Jacobian is E' = E/<(0,0)>. This is the form used in `evidence/sha3_torsor_r2_11_630_2026-12-27/` (a1 = 11, a3 = 630). Its derivation and the exact correspondence with the Kummer class y(P) mod cubes must be re-derived from Cohen-Pazuki ("Elementary 3-descent with a 3-isogeny", arXiv 0903.4963) before use; if the source and the project's torsor disagree, the work stops and the conflict is shown to the owner.
- Selmer set: classes d supported on S = {primes of bad reduction} union {3}, with C_d(Q_p) nonempty for every p in S union {infinity}. The restriction to S-supported classes is a theorem to be confirmed in the same source; for p outside S the condition holds automatically for unramified classes.
- Real place: C_d(R) is nonempty (odd degree in the cube variables); recorded as a check, not assumed.
- Local test at p: C_d(Q_p) nonempty. Two certificate types:
  - Soluble: a primitive solution mod p^k together with a Hensel witness (a partial derivative of valuation v with k at least 2v+1), checked by a separate verifier function.
  - Insoluble: exhaustive enumeration of primitive solutions mod p^k (k small, for example up to 4 at p = 3, up to 2 elsewhere) showing none exist; the enumeration size and k are recorded.
  Any class where neither certificate is reached at the budgeted k is reported UNDECIDED, and the curve is reported INCOMPLETE for that criterion. No guessing, no sampling-based "probably".
- Group check: the set of accepted d must be closed under multiplication and have size a power of 3. Failure of closure is a bug signal, not a result.

## 3. Stages
- Stage 1 (this spec's scope): Sel^phihat(E') over Q, classes in Q(S,3). Pure rational arithmetic. This is the side that carries the excess on 13 of the 17 rank-2 controls and on the main family (dimension 4 on the E' side).
- Stage 2 (separate approval): Sel^phi(E) over K = Q(zeta_3), minus part of K(S,3), using a Z[omega] module written from scratch (Eisenstein integers, norm-Euclidean division, factorisation of rational primes by p mod 3). Needed for the 4 curves with excess on the E side. Not started under this spec.
- Stage 3 (not proposed): full 3-Selmer group by Schaefer-Stoll p-descent. Mentioned only to say it is out of reach for this budget.

## 4. Inputs and ground truth
- Curve set A, preregistered: the 17 rank-2 positive controls (10 part 1, 7 part 2); stored descent and direct dimensions exist (`evidence/sha3_rank2_controls_2026-12-27/`, `.../sha3_rank2_part2_direct_2026-12-27/`). Expected Stage-1 value: 4 on the 13 curves with split (1,4); 1 on the 4 curves with split (4,1).
- Curve set B, blind: 300 curves drawn by a fixed seed from the 3,827-curve family. Stored descent dimension for each, taken from the committed evidence.
- Curve set C, control: 300 curves with a rational 3-torsion point and conductor below 500,000 drawn by fixed seed from the Cremona range via the already-installed elldata, used only to fetch the a-invariants; ranks from stored data or ellrank where stored data is absent. The expected Stage-1 dimension is not known in advance for C, so C is compared with the existing tool and with the inequality dim Sel^phi + dim Sel^phihat >= r + 1 only where both sides are available.
- Curve set D, published examples: the van Beek-Fisher examples (24060f, 63531c) and the Cohen-Pazuki worked examples. Selmer dimensions must be read from the papers themselves and recorded with page numbers before the code is run; none is taken from memory.
- Predictions (set A and B expected values, hashes of inputs) are written and hashed before the first run.

## 5. Method and files
New folder `evidence/sha3_independent_3descent_2026-12-27/` with `scripts/` (new code only; no import of any existing project script), `PREREGISTRATION.md`, `PREDICTIONS.json`, `work/`, `logs/`, `RESULT.md`, `SHA256SUMS`. PARI may be used only in a separate comparison script that reads the new code's output, never inside the new code. Factorisation by the new code uses its own trial division with Pollard rho, cross-checked once against PARI in the comparison script.
Order of work: (1) read and record the source statements of section 2; (2) write the verifier for certificates first, then the searcher; (3) test on set D; (4) run set A; (5) mutation tests; (6) run B and C; (7) comparison and report.

## 6. Success criteria (fixed before any run)
- I1: on set D, Stage-1 dimensions equal the published values.
- I2: on set A, dimension 4 on 13 curves and 1 on 4 curves, all complete (no UNDECIDED).
- I3: on set B and C, agreement with the existing tool on every curve that is complete; the number of UNDECIDED curves reported as a count and not hidden. Any disagreement is reported as a conflict and the run stops for investigation.
- I4: closure and power-of-3 size on every curve run.
- I5: for the curves with known rational points (set A generators), the class y(P) mod cubes of each point lies in the computed Selmer group (an independent plausibility test of the local conditions).
- I6: four planted bugs, each detected by at least one of I1 to I5: (a) skip the test at p = 3; (b) drop one bad prime from S; (c) accept on a mod-p solution without checking the Hensel condition; (d) wrong sign of a1. A planted bug that nothing detects means the test battery is too weak and is reported as such.
- Reporting: one table per criterion; failures listed with curve and reason; no weaker settings rerun inside the same run.

## 7. Budget and risks
- Compute: pure Python, 3 workers, 6 hours wall time, 1 GB disk; no downloads. The search space per curve is at most 3^|S| classes (|S| up to 7 in set A, so up to 2,187), each with a few local tests.
- Effort: Stage 1 is a few hundred lines plus tests. I cannot give a calendar estimate with confidence; the risk is in section 2 (getting the torsor and its local conditions exactly right at p = 3 and at primes where the cubic has bad reduction), not in the programming.
- Risks: conceptual error shared with the existing tool (mitigated by I1, I5, I6); UNDECIDED at p = 3 for large a-invariants (reported, not hidden); the correspondence between the plane cubic and the Kummer class off by a sign or an inversion (caught by I5 and I1); slow certificates for large primes (budget cap).
- This does not change what the project may claim. At best it moves the 17 controls and a sample of the family from "one implementation" to "two implementations by the same author".

## 8. Decisions needed from the owner
1. Approve Stage 1 as scoped, with the 6-hour cap.
2. Approve Stage 2 now or after Stage 1 results.
3. Whether to prepare, in parallel, a plain verification package for a Magma user (curve list, the exact quantity to compute, expected values, hashes). This needs no new computation and is the stronger independent check.

## 9. Verification checklist (for delivery)
- [ ] Source statements of section 2 recorded with page references; any conflict with the project's torsor shown to the owner before coding.
- [ ] Predictions and inputs hashed before the first run.
- [ ] New code imports no existing project script and no PARI or Sage (checked by an import audit).
- [ ] I1 to I6 evaluated and tabulated; UNDECIDED counts stated.
- [ ] Planted-bug results reported, including any not detected.
- [ ] All files hashed; manifest updated; no deletion, no download, no commit without approval.

## Execution record, 2026-12-27 (appended)
Stage 1 approved by the owner in chat and run; the Magma verification package was prepared (not sent). Results: evidence/sha3_independent_3descent_2026-12-27/RESULT.md. I1 (published examples): 133 of 133. I2 (17 controls): 17 of 17. I3 (blind family sample of 300): 300 of 300; extension to all 3,827 family curves: 3,827 of 3,827; 0 undecided. I4 (closure and size): all accepted sets closed. I5 (point and torsion images inside the Selmer set): all. I6 (four planted bugs): all detected. A regression in the first engine versions was found by the closure check and corrected before any result was recorded; see RESULT.md. Set C (random rank 0 and 1 curves), Stage 2 (phi side) and Stage 3 were not run. Decision 3 (Magma package): done, folder evidence/sha3_magma_verification_package_2026-12-27/ (REQUEST.md). Decision 2 (Stage 2 now or later) remains open.

## Addendum, 2026-12-27: Stage 2 and set C approved and specified
Owner approval in chat: "yes, run Stage 2 now and set C". Method and sources: SOURCES.md S7-S11 in evidence/sha3_independent_3descent_2026-12-27/. Stage 2 computes dim Sel^phi(E) from the Cohen-Pazuki Theorem 4.1 cubics over Q_p with the same certified local test as Stage 1 (new file scripts/stage2.py; scripts/indep3.py is frozen). Candidate classes: zeta3^j times products of {1, pi_i, conj pi_i} over split primes. Criteria, fixed before any run: J1 published and lemma values (24060f1; E_kp with p = 2 mod 3) all match; J2 the 17 controls match the stored dim Sel^phi (13 curves 1, 4 curves 4); J3 all 3,827 family curves match the stored dim Sel^phi, 0 undecided; J4 the accepted sets are closed under multiplication; J5 widening the candidate set to all split primes of the discriminant of E^ adds no accepted class; J6 four planted bugs (skip p = 3, drop one prime, accept without Hensel, drop the unit class zeta3) are detected; J7 for set C, both Stage 1 and Stage 2 dimensions equal the first implementation's on every complete curve, 0 disagreements, undecided reported. Combined check for sets A, F, C: dim Sel^phi + dim Sel^phihat >= rank + 1 (using certified or stored rank) and the parity relation. Budget: the remaining Stage-1 cap (6 h wall, 3 workers, 1 GB). Not covered: the full 3-Selmer group (Stage 3), curves without a rational 3-torsion point.

## Execution record, Stage 2 and set C, 2026-12-27 (appended)
Run after the owner's approval. J1 to J4, J7 and the combined check pass (70 + 17 + 300 + 3,827 + 298 curve-rows, 0 mismatches, 0 undecided in the plain runs). J5 (candidate-set completeness) is tested, not proved: 0 extra classes on 387 widened runs, 7 curves undecided at the cheap limit (see RESULT_STAGE2_AND_SETC.md). J6: three of five planted bugs detected; two mutations (dropping a prime from the check set) are undetected on every set and are reported as such. Stage 3 not run. Results: evidence/sha3_independent_3descent_2026-12-27/RESULT_STAGE2_AND_SETC.md.
