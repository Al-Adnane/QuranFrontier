# Fixes applied from the five-framing audit (2026-12-27)

Status: internal record. BSD remains OPEN. This lists what was changed or newly
certified in response to the audit, and what remains genuinely blocked.

## 1. A1 / positive control `681b1`

Audited directly with PARI/GP 2.19.1:

- conductor 681, rank 0, torsion `Z/2 x Z/2`, root number +1;
- analytic Sha `L(E,1)/ellbsd(E) = 9.000...`;
- isogeny-class degree matrix has entries 1, 2, 4 only; **no rational 3-torsion and no
  degree-3 rational isogeny**.

Consequence: `681b1` is **not a valid positive control for the rational-3-torsion
3-isogeny descent** used here. It is a positive control for a full 3-Selmer/3-descent
engine. The actual positive controls for this pipeline are 7 rank-0, 28 rank-1 and 10
rank-2 rational-3-torsion curves, all giving excess 2. Full audit:
`positive_control_681b1_audit_2026-12-27.md`.

## 2. Track B / I-1 closed with 3-hash provenance

- Direct Selmer agreement on all 3,827 family curves remains 3,827/3,827 with 0
  mismatches/errors/incomplete.
- Per-curve three-hash provenance was generated for all 3,827 curves:
  `H_script` = SHA-256 of `sel_phi_direct.py` (`b936ae91...`);
  `H_input_row` = SHA-256 of the exact family input row;
  `H_output_record` = SHA-256 of the canonical direct result JSON.
  File: `evidence/sha3_direct_selmer_full_2026-12-27/provenance_3hash.jsonl`
  (3,827 rows; all outputs present; summary in `provenance_3hash_summary.json`).
- Reproducibility: `reproduce_sha3_note.sh` PASS 9/9, 28/28, 50/50; 22 tests pass.

Limit: this closes the **computational** verification gate; it does not replace an
external mathematical review of the local formula, exact sequence, or software.

## 3. F2 local Tate-pairing certificate for E5: partial, failure mode found

Computed explicit F3 span bases and direct-script local dimension sums at p=2,3,7,19:

- direct dimension-sum check holds at all four primes;
- explicit span bases and annihilators are in
  `e5_local_tate_certificate_2026-12-27.json`;
- the standard dot pairing is **not** the local Tate pairing in these coordinates:
  at p=7 the two spans are both `[[1,0]]`, standard dot = 1, not 0; p=2 and p=3 have
  different phi/phihat coordinate-space dimensions (`2 vs 1`, `4 vs 2`).

Therefore F2 is **not closed**: the exact local pairing matrix / basis conversion
between `H^1(Q_p,E[phi])` and `H^1(Q_p,E'[phihat])`, including the p=3 ramified
filtration and real place, is still required. Full status:
`e5_local_tate_f2_status_2026-12-27.md`.

## 4. F3 pipe: scoped Lean 4 arithmetic certificate kernel-checked

Created `research/cqrf/problems/millennium/lean/E5Certificate.lean`, compiled with
Lean 4 core (no Mathlib, no `sorry`, no axioms of our own; `lean` exit 0). It proves:

- abstract dimension squeeze: if `sPhi+sP = r+1 = r+1+shaPhi+shaP` then
  `shaPhi=0 ∧ shaP=0`;
- E5 arithmetic certificate `2+1=2+1`, local dimension sums, family count totals
  `1980+981+817+33+12+4=3827`, `3811+16=3827`, rank-2 counts `10+5384+6=5400`.

Scope is explicitly **finite arithmetic only**: it does not formalize elliptic curves,
Galois cohomology, Selmer groups, the descent exact sequences, or a ternary-cubic
torsor. Full F3 remains a Mathlib Galois-cohomology project.

## 5. Boundary question kept strictly as a falsification test

- New bounded test: all 720 generation-box rank-2 candidates with
  `500,000 <= N <= 1,000,000` evaluated by the BSD-conditional analytic-Sha oracle:
  720 `ok`, **0 positives**, 0 nonintegral. This is a box sample, not exhaustive.
- The rank-2 search separately found direct-excess-2 rank-2 rational-3-torsion curves at
  higher conductors; the smallest among those 10 is `N=3,292,590` (`r2_11_630`,
  `Sha(E')[3]` dimension 2). This is a witness, not a smallest-conductor claim.
- Claims about `Sha[odd]` were removed/kept narrow: only `Sha[2]` and `Sha[3]` are
  computed; no conclusion about all odd-primary Sha is made.
- No "unconditional rank-2 BSD via finite prime bound B" claim is made; finite-B
  saturation cannot yield unconditional saturation, and Cassels–Tate square rules
  remain conditional on finiteness.

## 6. Still blocked (not fixed by this pass)

1. Full 3-Selmer dimension sweep (`dim Sel_3`, `delta_3`) — no Magma/3-descent engine.
2. Exact genus-1 torsor equations for the 10 rank-2 Sha classes — explicit cohomology
   classes exist, torsor construction not done.
3. Unconditional E5 Sha[3] = 0 / exact E5 saturation-regulator certificate — numerical
   regulator matches are not proofs; M1 exact 2-saturation + Arb certificates cover E1–E4
   only, not a full exact E5 proof.
4. Full F2 local pairing annihilator module — needs explicit local duality pairing/basis
   conversion, especially p=3 and real place.
5. Full F3 Lean formalization — needs Mathlib Galois cohomology/descent exact sequence.
6. Beilinson–Bloch diagonal cycle height — deferred.

## Supersession note, 2026-12-27 (appended; earlier text unchanged)
Statements above that the Cassels-Tate pairing for r2_11_630 is "not computed", "unproven" or "NOT DONE" describe the state before the van Beek-Fisher implementation. The pairing has since been computed: see cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/RESULT.md (matrix alternating of rank 2, point classes in the kernel, non-zero on the classes 7 and 5, giving Sha(E)[3] = 0 and Sha(E')[3] = (Z/3)^2; 3-torsion only, BSD stays OPEN; one published example reproduced, the second not). The claim that the pairing is necessarily zero is refuted by that computation.

## Update 2026-12-27 (post-subagent run)

- The 10 rank-2 part-1 controls all have explicit torsors; all 17 rank-2 positives (10 part-1 + 7 part-2) now have explicit locally soluble torsor coverage.
- `r2_124_239` torsor was corrected in `sha3_torsor_r2_124_239_2026-12-27/`; old outbox certificate stays withdrawn.
- `r2_11_630` Cassels-Tate pairing was computed in `sha3_cassels_tate_pairing_2026-12-27/` (vBF 2.3; rank 2). E-side vBF 2.2 prototype reproduces Example 4.1 and computes a rank-2 matrix for `r2_124_239`.
- F2 p=3 wild basis conversion/annihilator verified in `e5_f2_p3_open_2026-12-27/`.
- See `ACTION_PLAN_2026-12-27.md` and `INFLIGHT_SUBAGENTS_2026-12-27.md` for current state.
