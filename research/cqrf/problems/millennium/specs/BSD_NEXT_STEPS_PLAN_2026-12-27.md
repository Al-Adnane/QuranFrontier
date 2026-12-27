# BSD next-steps plan (DRAFT FOR OWNER APPROVAL)

Date: 2026-12-27
Status: plan only. Nothing here is run, built, merged or committed. BSD remains OPEN in every document.

## 0. Decisions the owner must make first

**D1. The Quran stack versus the mathematics.** `specs/GOVERNANCE.md` says the Kahf / Nūr / Mujādilah lenses are design provenance only, and that "the lens never enters a claim, a grade, a tolerance, or a refusal payload." So the Quran stack cannot supply mathematical input to BSD. Your own memory note (`project_purpose_universal_translator`) also says the goal of QuranFrontier work is one math model that translates the Qur'an, and it asks that work be judged by whether it brings the translator closer to the Qur'an. BSD work is not obviously that. Please choose one:
- (a) keep BSD as a separate track with provenance-only framing in `GOVERNANCE.md`;
- (b) keep BSD as a separate track with no lens framing at all;
- (c) stop BSD work and return to the Qur'an model.

This plan assumes (a) or (b). It contains no verse-to-milestone mapping.

**D2. Retire the `3!` question.** Resolved by reading the code. `bsd_leading_coefficient.py` already divides by `r!` (lines 395, 397, 594), and its docstring states the formula as `L^(r)(E,1)/r!`. PARI's `ellanalyticrank` returns the raw `L^(r)(E,1)` (verified: the ratio to `lfun(L,1,3)` is 1.000… for N = 65428). So the code and the grid both use the BSD formula correctly. The grid's `sha_pred` text is consistent with this. The rank-2 check that was meant to test this (advisor's point) has not been rerun; it is a test, not an open question. Owner decision: accept retirement, or require the rank-2 rerun first.

## 1. Inventory: what is already on disk (checked 2026-12-27)

Evidence directory `research/cqrf/problems/millennium/evidence/`:

| File | Bears on | Status |
|---|---|---|
| `receipt_u2.md` | Phase 1 M2 (u = 2 receipt for (−11, 6)) | exists; contents not re-verified in this plan |
| `receipt_m16.md` | Phase 1 M3 (occlusion ladder, (−16, 16)) | exists; the 2/9 → 1/9 → 2 → 1 ladder reproduction not re-verified |
| `bsd_minimality_audit.json` | Phase 1 M1 (minimality defect) | exists; contents not re-verified |
| `bsd_saturation_r10.json` | saturation, R = 10 | exists; not re-verified |
| `bsd_twin_injection.json` | Phase 3 (twin injection) | exists; **out of scope** (see §6) |
| `bsd_elldata_crosscheck.json` | elldata cross-check | exists; not re-verified; should be checked before any `elldata` label is cited |
| `bsd_obligation_grid.json` | grid | regenerated 2026-12-27 with the four `analytic_rank` cells PROVED (machine-bounded) |
| `bsd_evidence.json` | R = 10 rank survey | exists; 438 curves, 0 contradictions (re-verified 2026-12-27 by reading the file) |
| `certified_lderiv/receipt_curve*.json`, `summary.md` | G1–G3 builder | exists; outcome `G3_BALL_EXCLUDES_ZERO_PENDING_G4` |
| `certified_lderiv/g4/receipt_curve*.json`, `g4_summary.md` | G4 reviewer | exists; `G4_CONFIRMED` on all four (re-verified by reading receipts) |
| `instrument_epoch.json` | instrument epoch | exists; not reviewed in this plan |

Milestones from the Phase 1 spec (`BSD_PHASE1_SPEC_2026-12-26.md`):
- M0 (baseline): not re-run in this plan. Earlier: 22 tests collected; `--check` ok.
- M1 (minimality audit): artifact exists; **verify** before marking done.
- M2 (u = 2 receipt): artifact exists; **verify** before marking done.
- M3 (occlusion receipt): artifact exists; ladder **not reproduced**; not done.
- M4 (hearing note): not built; out of scope (§6).
- M5 (registry, tests, report): not done; needs owner sign-off on the `--write` diff.

Git state (checked 2026-12-27):
- All `evidence/` files listed above are **untracked** (`??`). `git ls-files` returns 0 tracked evidence files. `git check-ignore` returns nothing, so they are not ignored.
- `tooling/registry.py` is modified (`M`), from before this work. Not touched here.
- Nothing has been committed. Owner decision: whether and when to commit the evidence tree.

## 2. Milestones, in order

### H — Harden the PROVED cells already in the grid (do first)

- **H1. Replace the 0.99 factor.** The G4 reviewer used a 0.99 factor on float endpoints when bounding |Γ| over the disk. Replace it with a rigorous Arb enclosure of `1/Γ` (entire, so bound it directly over the cell). Rerun all four curves. Pass: balls still exclude zero. Expected to pass given the 1e−118 aliasing margin, but it must be run.
- **H2. Tail-bound proof note.** Write the hand derivation of the tail bound as `evidence/certified_lderiv/tail_bound_proof.md`, with each inequality named and cited. Not a machine proof; say so.
- **H3. Root-number cell.** Add a `.root_number` cell (PROVED, machine-bounded: PARI `ellrootno`, −1 on all four) and have `.analytic_rank` cite it.
- **H4. Receipt test.** Add a test that the cited receipts exist, show `G4_CONFIRMED`, and carry the script sha256 recorded in the G4 receipts.
- **H5. Stale text.** `BSD_CYCLE1_2026-12-26.md` still says the analytic-rank row is NUMERICAL, and its gp "Reproduce" block does not run as written. Annotate both (do not delete) after owner approval.

### C — Calibrate on known answers outside the box

- **C1. Curve 5077a (rank 3).** This is the Bühler–Gross–Zagier (1985) precedent for the same rank-3 chain. Verify the citation and the rank before using it. Get the L-value from LMFDB or the paper, not from memory. The builder's tooling currently accepts only the `y² = x³ + Ax + B` short form; 5077a needs a general a-invariant model, so the tool must be extended first. Pass: certified ball excludes zero and matches the published or LMFDB value.
- **C2. Curve 389a1 (rank 2).** Use the even-order version (see E below). Pass: algebraic rank and analytic order agree, and the ball for `L''(1)` excludes zero.
- **C3. Sha = 4 curve at conductor 571.** Confirm the label in PARI `elldata` first; the earlier text search was unreliable (it matched substrings across many files). Then check that the `#Sha_pred` computation gives 4 (or state why not). Pass: the label is confirmed from the data, and the output is 4 or a documented discrepancy.

### E — Extend the proven rank chain across the boxes (main yield)

- **E0. Fix parameters before any run.** Record r, R, N_nodes, precision and the tail target in a committed file before the first run. A run that changes them is void.
- **E1. R = 10, all 438 curves, case by case.**
  - Rank 0: certified `L(1) ≠ 0` plus GZK.
  - Rank 1: certified `L'(1) ≠ 0` with root number −1, plus GZK.
  - Rank 2: root number +1 makes the order even; algebraic rank 2 rules out order 0; certified `L''(1) ≠ 0` caps the order at 2.
  - Pass per curve: the ball excludes zero and the root number and PARI rank agree.
  - Any ball containing zero is reported `PRECISION_BOUNDED` and listed, not dropped. Any mismatch with PARI's rank stops the run and is reported.
- **E2. R = 20.** First reproduce and write to disk the R = 20 survey that `BSD_CYCLE1` cites but that is not on disk (1,676 non-singular pairs). Deduplicate isomorphic pairs: the plan uses 1,674 classes, but that is not verified; compute the classes directly by the scaling `(a,b) ~ (u⁴a, u⁶b)` and report the count. Then run E1's chain on the rank-≤2 curves.
- **E3. Output.** One PROVED (machine-bounded) cell per curve and stratum. `general.rank_eq_an_ge2` stays OPEN.

### M — Mordell–Weil certificate for the four rank-3 curves (the consolidated deliverable)

Goal: this is the single consolidated deliverable for the rank-3 track. For each of the four curves (65428, 66848, 88024, 274784), it should establish:
1. E(Q) has rank exactly 3, with an explicit provably saturated basis P1, P2, P3 (not "ellrank returned points" and not "saturation checked up to primes < 100").
2. The exact regulator, as the determinant of the height pairing on that basis.
3. Analytic rank = algebraic rank = 3, combining the G4-certified L'''(1) ≠ 0, root number −1 and Gross–Zagier–Kolyvagin.
4. Ш(E)[2^∞] = 0 (already derived from the 2-Selmer computation), and the exact local data (Tamagawa numbers, torsion, bad primes).
5. The quotient #Ш_pred = 1 as an exact formula with the exact regulator. Still conditional on BSD.

Written as a short methods note with the four machine-checkable JSON certificates and one reproduction command per curve. The contribution is independent certification and reproducibility, not first discovery.

Source note: the framing above comes from a pasted proposal that cites three arXiv identifiers (2612.40668, 2612.39903, 2612.39936) for current work on heights and p-adic rigidity. Those identifiers have not been checked by me and are not cited in any deliverable until they are.

- **M0. Novelty check first.** Check LMFDB and Cremona tables for these generators and regulators, and check the three cited arXiv listings. Owner decision if the tables already list them.
- **M1. Full saturation (= S1).** Derive an explicit index bound from a canonical-height lower bound, and choose the method (height lower bounds, elliptic-logarithm reduction, LLL, or a Mordell–Weil sieve) before implementing. Cite each method from its source, not from memory. Pass: for each basis, the bound shows index 1 at all primes, or the index is found and reported.
- **M2. Exact regulator.** Determinant of the height pairing on the saturated basis, with the height computed to stated precision and the result enclosed.
- **M3. Certificate.** Per curve: the points, the saturation bound, the regulator enclosure, the local data (Tamagawa numbers, torsion, bad primes), and the receipt hashes. Machine-checkable JSON.
- **M4. Reproduction command.** One command per curve that regenerates the certificate from the script.
- **M5. Output.** Feeds S2 (the conditional quotient, below). Does not change any PROVED status except the saturation and regulator cells.

Bounds in this stage are the owner's decision to accept or revise: the plan does not fix a height bound or a sieve limit before M1's method is chosen.

### S — Leading coefficient for the four rank-3 curves

- **S2. Certified BSD quotient.** From M2's exact regulator, compute a certified enclosure of the quotient. Record it as a **CONDITIONAL** cell: "under BSD, #Sha = 1". Not PROVED.
- **S3. Ш[3] feasibility note only.** Check whether PARI 2.19 has any 3-descent; whether Sage or Magma can be installed here. Preliminary: `ellisomat` returns an isogeny class of size 1 for each of the four curves, which suggests no rational 3-isogeny. The reading of `ellisomat`'s output is unverified and must be checked against the PARI documentation before it is relied on. Build nothing before approval.

### P — p-adic diagnostic stage (diagnostic only, never a proof step)

Verified now: p = 5 is a good ordinary prime for all four curves (no conductor is divisible by 5; a₅ = −2, −1, −2, −2, nonzero mod 5). The grid's `padic_L` cell says the first good ordinary prime is p = 47; that is wrong, and the cell should be annotated after approval.

- **P1. Compute** `ellpadicL` at p = 5 for each curve (and p = 47 for comparison, if the stack allows).
- **P2. Compare** the leading term of the p-adic L-function with the algebraic prediction from M2's regulator and the local data. Report the comparison as a number, with no tolerance chosen after the fact.
- **P3. Stop condition.** If `ellpadicL` runs out of memory, as it did at p = 47, record `RESOURCE` and stop. Do not change the method to get a result.
- **Grid status.** Any output is `NUMERICAL` or `CONDITIONAL` at most. It is never a PROVED cell and never an input to a proof chain.

### T — Track T ledger (document only)

- List what is proved and under which hypotheses: modularity (Wiles et al.), Gross–Zagier, Kolyvagin, Kato, Skinner–Urban, Bühler–Gross–Zagier (for the rank-3 precedent).
- List what is open: general rank ≥ 2 equality; Ш finiteness for rank ≥ 2; the exact order of Ш.
- Place each grid cell in one of those groups. No new computation.

## 3. What this plan does not claim

- BSD is not proved, and no milestone upgrades its status.
- Rank 3 for the four curves is not a general result. The chain is machine-bounded and depends on PARI's 2-descent and on the hand-derived tail bound.
- The `#Sha_pred = 1` reading is a consistency check under the conjecture, not a computed value of `Ш`.
- Nothing from the Quran stack is evidence (see D1).

## 4. Rules

- Parameters are committed before any run (E0).
- Every receipt carries the script sha256, exit code and library versions.
- Agents only after approval, one per curve or per stratum, each with its own write path.
- Nothing is committed or written to the registry without owner sign-off.

## 5. Owner decisions required

1. D1: how the Quran stack relates to this track (a, b or c).
2. D2: accept retirement of the `3!` question, or require the rank-2 rerun first.
3. Approval of H1–H5, then C1–C3, then E0–E3, one stage at a time.
4. Whether to commit the untracked evidence tree, and when.

## 6. Out of scope

- The hearing and occlusion stack (`BSD_HEARING.md`, the occlusion receipt design) and its M4 note.
- Twin injection beyond what is already on disk.
- The A8/A9 taxonomy and kernel work, which does not bear on BSD.
- The ML model, as a source of mathematical hypotheses. It stays out of the BSD lane unless it produces number-theoretic hypotheses that can be tested. Its only permitted use is as a ranking aid for candidate curves or primes, which the owner must approve separately.

## 7. Checklist

- [ ] D1 decided
- [ ] D2 decided
- [ ] H1–H5 approved and run
- [ ] C1–C3 approved and run
- [ ] E0 parameters committed; E1–E3 approved and run
- [ ] M0 novelty check done (LMFDB, Cremona, the three arXiv listings); M1–M5 approved and run (M is the consolidated deliverable)
- [ ] S2 conditional quotient approved (after M2)
- [ ] S3 Ш[3] note written (note only; ellisomat reading verified against docs)
- [ ] P1–P3 approved and run (p = 5 diagnostic; grid p = 47 claim annotated)
- [ ] T ledger written
- [ ] Owner approves commit of the evidence tree

Nothing in this checklist is complete. This plan is not approved and nothing in it has been run.

## Supersession note, 2026-12-27 (appended; earlier text unchanged)
Statements above that the Cassels-Tate pairing for r2_11_630 is "not computed", "unproven" or "NOT DONE" describe the state before the van Beek-Fisher implementation. The pairing has since been computed: see cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/RESULT.md (matrix alternating of rank 2, point classes in the kernel, non-zero on the classes 7 and 5, giving Sha(E)[3] = 0 and Sha(E')[3] = (Z/3)^2; 3-torsion only, BSD stays OPEN; one published example reproduced, the second not). The claim that the pairing is necessarily zero is refuted by that computation.
