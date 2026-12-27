# Independent Stage-1 3-isogeny descent: result (2026-12-27)

Status: machine-bounded, second implementation by the same author. BSD remains OPEN. Authority: owner approval in chat; spec `specs/SHA3_INDEPENDENT_3DESCENT_SPEC_2026-12-27.md`; preregistration `PREREGISTRATION.md` (hashed 22:24:23 UTC, before the engine was run on any set).

## What was built
`scripts/indep3.py` (stdlib and numpy only; import audit clean, no PARI, Sage, sympy or project script): dim Sel^phihat(E') for Tate-form curves y^2 + a1 xy + a3 y = x^3, by Cohen-Pazuki Theorem 3.1 (SOURCES.md S2, S3). A class u is accepted iff the cubic u1 X^3 + u2 Y^3 + (8 a3/(u1 u2)) Z^3 - 2 a1 XYZ = 0 is soluble over Q_p for every p in a finite set (primes of 6 a3 (a1^3 - 27 a3), plus primes of 2 a3). Local solubility is certified: a Hensel witness (soluble) or an exhaustive residue-disc tree that dies (insoluble); anything else is UNDECIDED. Input conversion to Tate form: `scripts/tate.py` (Fractions, discriminant preserved, checked on every curve).

## Results (final engine, hashes in work/ENGINE_FINAL_HASHES.txt)
| set | curves | dimension equals expected | undecided | accepted set closed under multiplication | images of points and torsion inside Selmer |
|---|---|---|---|---|---|
| D published (van Beek-Fisher Ex. 4.2 + Cohen-Pazuki Lemma 7.1, E_kp, k in {1,2,4}, p < 200) | 133 | 133 | 0 | 133 | 133 |
| A rank-2 controls (13 curves dim 4, 4 curves dim 1) | 17 | 17 | 0 | 17 | 17 (generators and torsion) |
| B blind family sample (seed 20261227) | 300 | 300 | 0 | 300 | 300 (torsion only) |
| F full family, 3,827 curves (extension beyond the spec, run after the engine was frozen) | 3,827 | 3,827 | 0 | 3,827 | 3,827 (torsion only) |
Expected values: D from the published sources (24060f1: Sel^phihat = <2,3,5>, dimension 3); A, B, F from the stored direct Selmer results of this project's first implementation. So D is a comparison with the literature, A, B, F are comparisons between two implementations by the same author. Set C (random Cremona curves of rank 0 and 1) was NOT run: it needs conversions and a run of the first implementation on new curves; it is open.

## Checks of the checking
- No-cache mode (every class tested directly, instead of one test per local class): identical results on D, A, B. This confirms, for these curves, the Cohen-Pazuki statement that solubility depends only on the class of u in Q_p*/Q_p*^3.
- Separate brute-force verifier (`scripts/verify_brute.py`, own code path, all primitive solutions mod p^k for p in {2,3,5,7,11,13}): 6,006 local verdicts agree, 0 disagree, 6 beyond brute range, on 12 + 12 + 25 curves of A, D, B (log: logs/verify_brute.log). 
- Planted bugs (D, A, B, F): skip p = 3: caught (19 mismatches in D, 9 in B, 64 in F); drop one prime of the check set: caught (22, 5, 41); accept a mod-p point without the Hensel condition: caught (95, 73, 849); flip the sign of the cross term: caught (A: 1, B: 40, F: 525; not visible in D because a1 = 0 there). Every planted bug was detected by at least one set.
- A regression found and fixed during the run: the first engine (v1, `work/indep3.v1_frozen_2226.py`) could not decide 2 family curves (349734v1, 482118y1): modulo p = 757 and 883 the cubic reduces to a triangle of lines permuted by Frobenius, so it has no F_p-points and the class is genuinely insoluble, but v1 only enumerated exhaustively for p <= 500. v2 enumerates level 1 by polynomial root finding. The first v2 draft returned only three residues for an identically-zero fibre polynomial and produced 103 curves with non-closed Selmer sets; the closure check (I4) exposed it, and it was corrected before any result was recorded. All sets were rerun with the final engine; the numbers above are from the final engine only.

## Limits
- Same author, same mathematics. Agreement with the literature (set D) is the only comparison not made by me. A misreading of Theorem 3.1 shared by both implementations would show up in D; none did (133 of 133, including the dimension-3 curve 24060f1 and both dimension-1 and dimension-2 Cohen-Pazuki cases).
- Stage 1 computes the phihat side only. The phi side (4 of the 17 controls carry their excess there) and the full 3-Selmer group are not computed. Stage 2 needs a separate approval.
- Dimension of Sel^phihat alone does not give the excess; the claim "Sha[3] = 0" for the family rests on both sides.
- Agreement here confirms the stored Sel^phihat dimensions only. It says nothing new about analytic Sha, rank, or BSD.
- Expected values for A, B, F were produced by this project's first implementation; they are not published values.

## Files
PREREGISTRATION.md, SOURCES.md, HASHES.txt, comparison.json, work/ (input sets, frozen engine hashes, v1 engine), scripts/, logs/ (all run outputs including mutation and no-cache runs), SHA256SUMS.

## Update 2026-12-27 (later): set C and engine v3
Set C (298 random curves) was run: Stage 1 matches the first implementation on 298 of 298 after the exhaustive-prime limit was raised from 20,000 to 200,000 (two curves had been undecided at a prime near 30,000; v2 engine kept in work/indep3.v2_final_2237.py; sets D, A, B, F rerun with identical results). Stage 2 and the combined check are in RESULT_STAGE2_AND_SETC.md. The statement above that set C was not run is superseded.
